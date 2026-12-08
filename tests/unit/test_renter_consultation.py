import json
from unittest.mock import AsyncMock

import httpx
import pytest

from homespace_ai.application import renter_search_state as rs
from homespace_ai.application.renter_consultation import validate, parts
from homespace_ai.application.renter_criteria import normalize, grounded_future_plans
from homespace_ai.clients.generative import OpenAIGenerativeClient
from tests.unit.listing_fakes import IDS, make_assistant, search, c
from tests.unit.test_listing_tool_planner import CAT, TODAY, strict
from tests.unit.test_openai_generation import completed, mock_http, settings


@pytest.mark.parametrize('plan',[
    'tương lai có thêm ông bà ở cùng', 'tương lai có em bé',
    'sau này làm việc ở nhà', 'dự định đón em gái về ở',
    'tháng sau chuyển sang làm ca đêm', 'sau này nuôi mèo',
    'tương lai có thêm 2 người ở cùng',
])
def test_future_circumstances_and_budget_survive_model_omissions_on_existing_search(plan):
    question=f'Hai vợ chồng, {plan} cần tìm nhà 6 triệu ở phường Gò Vấp'
    previous=rs.empty_state() | {'context':{'occupants':2}}
    update=normalize(question, search(ward='Gò Vấp',city='HCM').arguments,CAT,previous,TODAY)
    assert update['futurePlans']==[plan]
    assert update['context']['occupants']==2
    assert any(c['field']=='rent.monthly_amount' and c['value']=='6000000' and c['op']=='lte' for c in update['constraints'])
    assert not any(c['field'].endswith('max_occupants') and int(c['value'])>2 for c in update['constraints'])


def test_invented_future_household_count_is_overridden_by_stated_current_count():
    question='Hai vợ chồng, tương lai có thêm ông bà ở cùng cần tìm nhà 6 triệu ở phường Gò Vấp'
    args=search(c('occupancy.max_occupants','gte',4),ward='Gò Vấp',city='HCM',context={'occupants':4}).arguments
    update=normalize(question,args,CAT,None,TODAY)
    assert update['context']['occupants']==2
    assert int(next(c['value'] for c in update['constraints'] if c['field']=='occupancy.max_occupants'))==2


@pytest.mark.asyncio
async def test_search_uses_model_consultation_without_extra_context_call_or_case_specific_question():
    plan='tương lai có thêm ông bà ở cùng'
    a=make_assistant(search(ward='Gò Vấp',city='HCM'))
    note='Nếu ông bà sẽ ở cùng lâu dài, nên cân nhắc không gian riêng và việc đi lại; hiện chưa xác minh được mức phù hợp đó.'
    question='Ông bà dự định ở thường xuyên hay chỉ thỉnh thoảng ghé ở?'
    a.generative_client.boundary_decision['contextAdvice']={'sourceQuotes':[plan],'note':note,'question':question}
    result=await a.try_answer(f'Hai vợ chồng, {plan} cần tìm nhà 6 triệu ở phường gò vấp',[],'grandparents')
    assert note in result.answer and question in result.answer
    assert 'em bé' not in result.answer and 'nghề gì' not in result.answer
    assert '6 triệu/tháng' in result.answer
    assert len(a.generative_client.boundary_calls)==1
    evidence=a.generative_client.boundary_calls[0]
    assert plan in evidence['consultationQuotes']
    assert result.listing_context['searchState']['futurePlans']==[plan]
    assert question in result.listing_context['searchState']['guidanceAsked']


@pytest.mark.asyncio
async def test_native_consultation_schema_limits_sources_to_actual_context(monkeypatch):
    plan='sau này làm việc ở nhà'
    response={'candidateAssessments':[],'selectedId':None,'comparedListingIds':[IDS[0]],'advantages':[], 'tradeoffs':[],
        'mainRecommendation':{'listingId':None,'fields':[]},
        'contextAdvice':{'sourceQuotes':[plan],'note':'Bạn nên cân nhắc chỗ đặt bàn làm việc.','question':None}}
    calls=mock_http(monkeypatch,[httpx.Response(200,json=completed(json.dumps(response)))])
    evidence={'candidates':[],'mainListings':[{'id':IDS[0],'usefulReasonFields':[]}],
        'recommendMain':True,'factMatrix':{'areaM2':{}},'consultationQuotes':[plan]}
    result=await OpenAIGenerativeClient(settings()).generate_value_advice('Tư vấn giúp mình',evidence)
    schema=json.loads(calls[0].content)['text']['format']['schema']
    strict(schema)
    assert schema['properties']['contextAdvice']['properties']['sourceQuotes']['items']['enum']==[plan]
    assert result['contextAdvice']==response['contextAdvice']


def test_unverified_context_and_repeated_questions_do_not_become_advice_or_search_changes():
    valid={'sourceQuotes':['tương lai có thêm ông bà ở cùng'],'note':'Cần kiểm tra không gian sinh hoạt.','question':'Ông bà ở lâu dài không?'}
    assert validate(valid,['sau này nuôi mèo']) is None
    assert validate(valid | {'constraints':[]},valid['sourceQuotes']) is None
    assert validate(valid | {'note':'Các phòng đều tối đa 2 người.'},valid['sourceQuotes']) is None
    clean=validate(valid,valid['sourceQuotes'])
    note,question=parts({'contextAdvice':clean},{'guidanceAsked':[valid['question']]})
    assert note and question is None
    assert validate(valid | {'question':'Phòng có bàn làm việc không?'},valid['sourceQuotes'])['question'] is None


def test_current_or_past_circumstances_cannot_become_future_plans():
    assert grounded_future_plans('Mình đã nghỉ hưu',['Mình đã nghỉ hưu'])==[]
    assert grounded_future_plans('Mình đang học đại học',['đang học đại học'])==[]
    assert grounded_future_plans('Mình làm việc tại nhà',['làm việc tại nhà'])==[]
    assert grounded_future_plans('Vài tháng nữa chuyển sang làm tại nhà, tìm phòng 6 triệu')==['tháng nữa chuyển sang làm tại nhà']


def test_generic_life_context_is_not_a_named_study_or_work_destination():
    from homespace_ai.application.renter_guidance import profile_update
    assert 'studyPlace' not in profile_update('Mình học đại học',{'studyPlace':'đại học'})
    assert 'workPlace' not in profile_update('Mình làm việc tại nhà',{'workPlace':'làm việc tại nhà'})
    assert profile_update('Mình học tại IUH',{'studyPlace':'IUH'})['studyPlace']=='IUH'
