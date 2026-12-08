import pytest

from homespace_ai.application.search_summary import lines
from homespace_ai.application import renter_search_state as rs, renter_guidance as guidance
from tests.unit.listing_fakes import make_assistant, search, c
from tests.unit.test_listing_tool_planner import CAT


@pytest.mark.parametrize('amount,display', [('6000000','6'),('10000000','10'),('8500000','8,5')])
def test_money_summary_keeps_value_and_replaces_capacity_branches_with_renter_count(amount,display):
    state=rs.empty_state() | {'location':{'ward':'Phường Gò Vấp'},'context':{'occupants':2},
        'constraints':[c('rent.monthly_amount','lte',amount),c('occupancy.max_occupants','gte',2)],
        'alternatives':[[c('category','eq',kind),c('occupancy.max_occupants','gte',2)] for kind in ('HOUSE','APARTMENT','ROOM')]}
    summary=' · '.join(lines(state,CAT))
    assert summary==f'Phường Gò Vấp · 2 người ở · tiền thuê tối đa {display} triệu/tháng'


@pytest.mark.asyncio
async def test_reported_family_search_mentions_child_without_generic_profile_question_even_if_planner_omits_family():
    a=make_assistant(search(c('rent.monthly_amount','lte',6000000),ward='Gò Vấp',city='HCM'))
    result=await a.try_answer('Hai vợ chồng, tương lai có em bé cần tìm nhà 6 triệu ở phường gò vấp',[],'family-report')
    saved=result.listing_context['searchState']
    assert saved['renterProfile']['persona']=='FAMILY'
    assert saved['futurePlans']==['tương lai có em bé']
    assert saved['context']['occupants']==2
    assert 'tương lai có em bé' in result.answer
    assert 'chưa đánh giá đủ' in result.answer
    assert 'ngành nào' not in result.answer and 'nghề gì' not in result.answer
    assert 'Lựa chọn 1:' not in result.answer and 'Số người ở tối đa (mọi loại hình)' not in result.answer
    assert guidance.followup_question(rs.empty_state()) is None


def test_non_child_future_plan_does_not_trigger_baby_question():
    assert guidance.followup_question(rs.empty_state() | {'renterProfile':{'persona':'FAMILY'},'futurePlans':['sau này chuyển nơi làm việc']}) is None
