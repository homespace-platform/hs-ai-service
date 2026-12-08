"""Natural role/context replies must consult the shortlist, not repeat its search table."""
from copy import deepcopy
import json
from unittest.mock import AsyncMock

import httpx
import pytest

from homespace_ai.application import renter_guidance as guidance, renter_search_state as rs
from homespace_ai.application.renter_criteria import normalize
from homespace_ai.application.renter_context_intake import read_context
from homespace_ai.clients.generative import GenerationUnavailableError, OpenAIGenerativeClient
from homespace_ai.tools.listings import ListingToolError
from tests.unit.listing_fakes import IDS, c, search
from tests.unit.test_listing_tool_planner import CAT, TODAY, strict
from tests.unit.test_openai_generation import completed, mock_http, settings
from tests.unit.test_renter_profile_advice import profile_setup


def interpreted(persona,quote,groups,changed=(),future=(),clear_future=False):
    return {"persona":persona,"descriptionQuote":quote,"adviceGroups":groups,"newCriteriaQuotes":list(changed),
            "needs":[],"futurePlans":list(future),"clearFuturePlans":clear_future,
            "studyPlace":None,"workPlace":None}


@pytest.mark.asyncio
async def test_bare_occupation_answers_our_question_without_searching_for_a_place():
    a,state,history=profile_setup()
    history[-1]['content'] += '\nBạn làm nghề gì hoặc đang học ngành nào?'
    a.generative_client.generate_renter_context=AsyncMock(return_value=interpreted('WORKING','điều dưỡng',['HEALTHCARE','TRANSPORT']))
    result=await a.try_answer('điều dưỡng',history,'occupation',state=state)
    assert result.status=='ANSWERED' and a.planner.calls==0
    assert result.listing_context['searchState']['renterProfile']['description']=='điều dưỡng'
    assert result.listing_context['searchState']['target']==state['target']
    assert result.listing_context['searchState']['nearby']==state['nearby']


@pytest.mark.parametrize("question,persona", [
    ("đi học", "STUDENT"),
    ("đi làm", "WORKING"),
    ("tôi là sinh viên thì nên chọn phòng nào?", "STUDENT"),
    ("Mình là người đi làm, nên chọn phòng nào?", "WORKING"),
    ("Tôi muốn thuê cho gia đình thì nên chọn phòng nào?", "FAMILY"),
])
@pytest.mark.asyncio
async def test_advice_tail_does_not_send_a_known_persona_to_the_old_detail_table(question,persona):
    a,state,history=profile_setup()
    before=deepcopy(state)
    assert guidance.profile_only_reply(question)
    result=await a.try_answer(question,history,"exact-user-report",state=state)
    assert result.status=="ANSWERED" and result.listing_ids==IDS[:4]
    assert "| Điểm phù hợp để cân nhắc |" in result.answer and "| Ảnh |" not in result.answer
    assert "quanh phòng |" in result.answer and len(a.tools.nearby_calls)==1
    assert a.planner.calls==0 and not a.tools.value_calls
    saved=result.listing_context["searchState"]
    assert saved["renterProfile"]["persona"]==persona
    for key in ("constraints","location","context","shown"): assert saved[key]==before[key]


@pytest.mark.parametrize("question,persona,quote,groups", [
    ("Mình làm điều dưỡng ca đêm, bạn tư vấn phòng nào hợp với mình?", "WORKING", "Mình làm điều dưỡng ca đêm", ["HEALTHCARE","TRANSPORT","SHOPPING"]),
    ("Tôi đã nghỉ hưu, trong các phòng trên tôi nên chọn phòng nào?", "OTHER", "Tôi đã nghỉ hưu", ["HEALTHCARE","SHOPPING","RECREATION"]),
    ("Mình bán hàng online tại nhà thì nên chọn phòng nào?", "OTHER", "Mình bán hàng online tại nhà", ["TRANSPORT","SHOPPING","FOOD_DRINK"]),
    ("Mình vừa học vừa làm ca tối, nên chọn phòng nào?", "STUDENT", "Mình vừa học vừa làm ca tối", ["EDUCATION","TRANSPORT","FOOD_DRINK"]),
])
@pytest.mark.asyncio
async def test_semantic_context_is_grounded_persisted_and_used_without_a_new_global_search(question,persona,quote,groups):
    a,state,history=profile_setup();before=deepcopy(state)
    assert guidance.contextual_consultation(question,state)
    a.generative_client.generate_renter_context=AsyncMock(return_value=interpreted(persona,quote,groups))
    result=await a.try_answer(question,history,"semantic-profile",state=state)
    assert a.planner.calls==0 and len(a.tools.payloads)==1 and a.tools.payloads[0]["scopeIds"]==IDS[:4]
    assert not a.tools.value_calls and result.listing_ids==IDS[:4]
    assert "| Điểm phù hợp để cân nhắc |" in result.answer and "| Ảnh |" not in result.answer
    profile=result.listing_context["searchState"]["renterProfile"]
    assert profile=={"persona":persona,"description":quote,"adviceGroups":groups}
    assert a.tools.nearby_calls[0][2]==groups
    assert a.generative_client.boundary_calls[-1]["confirmedCriteria"]["renterProfile"]==profile
    for key in ("constraints","location","context","shown"):
        assert result.listing_context["searchState"][key]==before[key]


@pytest.mark.asyncio
async def test_future_family_plan_informs_advice_without_changing_current_occupancy_or_search():
    a,state,history=profile_setup()
    question="Hai vợ chồng nhưng tương lai sẽ có em bé"
    plan="tương lai sẽ có em bé"
    assert guidance.self_context_statement(question)
    a.generative_client.generate_renter_context=AsyncMock(return_value=interpreted(
        "FAMILY","Hai vợ chồng",["HEALTHCARE","SHOPPING","EDUCATION"],future=[plan]))
    result=await a.try_answer(question,history,"future-family",state=state)
    saved=result.listing_context["searchState"]
    assert saved["futurePlans"]==[plan]
    assert saved["context"]==state["context"]
    assert all(c in saved["constraints"] for c in state["constraints"])
    assert any(c["field"]=="occupancy.max_occupants" and c["value"]==2 for c in saved["constraints"])
    assert not any(c["field"]=="occupancy.max_occupants" and c["value"]==3 for c in saved["constraints"])
    assert a.planner.calls==0 and not a.tools.value_calls
    assert a.generative_client.boundary_calls[-1]["confirmedCriteria"]["futurePlans"]==[plan]
    assert a.tools.nearby_calls[0][2]==["HEALTHCARE","SHOPPING","EDUCATION"]


@pytest.mark.asyncio
async def test_explicit_cancellation_removes_future_plan_without_dropping_room_filters():
    a,state,history=profile_setup()
    state["futurePlans"]=["tương lai sẽ có em bé"]
    state["renterProfile"]={"persona":"FAMILY","description":"Hai vợ chồng"}
    question="Mình không còn dự định có em bé nữa"
    assert guidance.self_context_statement(question)
    a.generative_client.generate_renter_context=AsyncMock(return_value=interpreted(
        None,None,[],clear_future=True))
    result=await a.try_answer(question,history,"cancel-family-plan",state=state)
    saved=result.listing_context["searchState"]
    assert saved["futurePlans"]==[]
    assert saved["context"]==state["context"] and saved["constraints"]==state["constraints"]
    assert a.planner.calls==0


def test_context_route_recognizes_solo_student_without_treating_gender_as_a_filter():
    assert guidance.self_context_statement("Mình là con gái, ở 1 mình lên học đại học")
    assert guidance.profile_update("Mình là con gái, ở 1 mình lên học đại học")=={}


@pytest.mark.asyncio
async def test_solo_student_context_can_consult_security_facts_without_inventing_a_security_filter():
    a,state,history=profile_setup()
    question="Mình là con gái, ở 1 mình lên học đại học"
    a.tools.details[IDS[0]]["amenities"].append({"code":"CAMERA","name":"Camera"})
    a.generative_client.generate_renter_context=AsyncMock(return_value=interpreted(
        "STUDENT",question,["TRANSPORT","SHOPPING"]))
    result=await a.try_answer(question,history,"solo-student",state=state)
    saved=result.listing_context["searchState"]
    assert saved["renterProfile"]["description"]==question
    assert saved["context"]["occupants"]==1
    assert not any(c["field"] in {"amenity.SECURITY_24_7","amenity.CAMERA"} for c in saved["constraints"])
    assert a.generative_client.boundary_calls[-1]["confirmedCriteria"]["renterProfile"]["description"]==question
    assert "| Thông tin bảo vệ/camera | Camera |" in result.answer
    assert "Tin chưa cung cấp thông tin về bảo vệ/camera" in result.answer


@pytest.mark.asyncio
async def test_future_plan_quotes_and_removal_must_be_grounded_in_current_message():
    generator=AsyncMock()
    generator.generate_renter_context.return_value=interpreted(None,None,[],future=["tương lai có em bé"])
    with pytest.raises(ListingToolError,match="Ungrounded renter context quotes"):
        await read_context(generator,"Hai vợ chồng đang tìm phòng",{})
    generator.generate_renter_context.return_value=interpreted(None,None,[],clear_future=True)
    with pytest.raises(ListingToolError,match="Ungrounded future plan removal"):
        await read_context(generator,"Mình vẫn dự định có em bé",{})


def test_initial_family_search_keeps_future_child_out_of_current_capacity_filter():
    question="Tìm phòng cho 2 vợ chồng ở Hạnh Thông HCM, tương lai sẽ có em bé"
    plan="tương lai sẽ có em bé"
    args=search(ward="Hạnh Thông",city="HCM",futurePlans=[plan],context={"occupants":2}).arguments
    update=normalize(question,args,CAT,None,TODAY)
    assert update["futurePlans"]==[plan]
    assert update["context"]["occupants"]==2
    assert any(c["field"]=="occupancy.max_occupants" and c["value"]==2 for c in update["constraints"])
    assert not any(c["field"]=="occupancy.max_occupants" and c["value"]==3 for c in update["constraints"])
    assert normalize(question,search(ward="Hạnh Thông",city="HCM",futurePlans=["trẻ sẽ đi học"]).arguments,
                     CAT,None,TODAY)["futurePlans"]==[plan]


@pytest.mark.asyncio
async def test_new_hard_criteria_in_a_role_question_still_reach_core_instead_of_being_ignored():
    a,state,history=profile_setup()
    a.generative_client.generate_renter_context=AsyncMock(return_value=interpreted("WORKING","Mình làm điều dưỡng",["TRANSPORT"],
        ["tăng ngân sách tối đa 5 triệu cho 4 người"]))
    a.planner.plan_result=search(c("rent.monthly_amount","lte",5000000),withinDisplayed=True,
        renterProfile={"persona":"WORKING","quote":"Mình làm điều dưỡng","adviceGroups":["TRANSPORT"]},
        context={"occupants":4})
    result=await a.try_answer("Mình làm điều dưỡng, tăng ngân sách tối đa 5 triệu cho 4 người",history,"hard-delta",state=state)
    assert a.tools.payloads[-1]["context"]["occupants"]==4
    assert {"field":"rent.monthly_amount","op":"lte","value":"5000000"} in a.tools.payloads[-1]["where"]["all"]
    assert result.listing_context["searchState"]["renterProfile"]["description"]=="Mình làm điều dưỡng"


def test_unverified_or_negated_context_is_not_saved_and_old_role_metadata_is_cleared_on_a_switch():
    assert guidance.profile_update("Tìm phòng phù hợp",{"persona":"OTHER","quote":"Tôi đã nghỉ hưu"})=={}
    assert guidance.profile_update("Nếu tôi đã nghỉ hưu thì sao?",{"persona":"OTHER","quote":"Nếu tôi đã nghỉ hưu"})=={}
    assert guidance.profile_update("Tôi không phải là sinh viên",{"persona":"STUDENT","quote":"Tôi không phải là sinh viên"})=={}
    profile=guidance.profile_update("Mình làm điều dưỡng",{"persona":"WORKING","quote":"Mình làm điều dưỡng","adviceGroups":["INVENTED"]})
    assert "adviceGroups" not in profile
    state=rs.empty_state()|{"renterProfile":{"persona":"OTHER","description":"Tôi đã nghỉ hưu","adviceGroups":["HEALTHCARE"]}}
    changed=rs.merge(state,{"renterProfile":{"persona":"STUDENT"}},"Tôi là sinh viên")
    assert changed["renterProfile"]=={"persona":"STUDENT"}
    assert rs.sanitize(rs.merge(None,{"renterProfile":profile},""))["renterProfile"]==profile


def test_semantic_role_text_is_not_a_listing_keyword_but_literal_search_remains_available():
    quote="Mình làm điều dưỡng ca đêm"
    args=search(keyword="điều dưỡng",renterProfile={"persona":"WORKING","quote":quote}).arguments
    update=normalize(quote+", bạn tư vấn phòng nào?",args,CAT,None,TODAY)
    assert update["keyword"] is None and update["renterProfile"]["description"]==quote
    assert normalize(quote+", tìm chữ điều dưỡng trong tiêu đề",args,CAT,None,TODAY)["keyword"]=="điều dưỡng"


@pytest.mark.asyncio
async def test_native_context_interpretation_has_no_slots_for_generated_listing_predicates(monkeypatch):
    calls=mock_http(monkeypatch,[httpx.Response(200,json=completed(json.dumps(interpreted("OTHER","Tôi đã nghỉ hưu",["HEALTHCARE"]))))])
    result,changed=await read_context(OpenAIGenerativeClient(settings()),"Tôi đã nghỉ hưu, tôi nên chọn phòng nào?",{})
    payload=json.loads(calls[0].content)
    schema=payload["text"]["format"]["schema"]
    strict(schema)
    assert "adviceGroups" in schema["required"] and "newCriteriaQuotes" in schema["required"]
    assert not ({"constraints","keyword","nearby","context","location"}&set(schema["properties"]))
    assert result["renterProfile"]["persona"]=="OTHER" and not changed and "tools" not in payload


@pytest.mark.parametrize("broken",["ungrounded","unavailable"])
@pytest.mark.asyncio
async def test_context_failure_asks_friendly_clarification_without_inventing_a_persona_or_room_conditions(broken):
    a,state,history=profile_setup()
    if broken=="ungrounded":
        a.generative_client.generate_renter_context=AsyncMock(return_value=interpreted("OTHER","Tôi đã nghỉ hưu",["HEALTHCARE"]))
    else:
        a.generative_client.generate_renter_context=AsyncMock(side_effect=GenerationUnavailableError("model down"))
    result=await a.try_answer("Mình làm điều dưỡng ca đêm thì nên chọn phòng nào?",history,"context-failure",state=state)
    assert result.status=="NEEDS_CLARIFICATION" and "chưa nắm chắc" in result.answer
    assert result.listing_context["listingIds"]==IDS[:4]
    assert not a.tools.payloads and not a.tools.nearby_calls and not a.tools.value_calls and a.planner.calls==0


@pytest.mark.parametrize("malformed", [{"persona":[]}, {"persona":"OTHER","adviceGroups":[{}]}])
@pytest.mark.asyncio
async def test_malformed_context_cannot_crash_the_chat_or_write_unverified_memory(malformed):
    a,state,history=profile_setup()
    a.generative_client.generate_renter_context=AsyncMock(return_value=malformed)
    result=await a.try_answer("Bác đã nghỉ hưu, bác nên chọn phòng nào?",history,"bad-context-shape",state=state)
    assert result.status=="NEEDS_CLARIFICATION" and result.listing_context["searchState"]["renterProfile"]==state["renterProfile"]
    assert not a.tools.payloads and not a.tools.nearby_calls
