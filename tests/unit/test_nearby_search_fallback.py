from copy import deepcopy
from unittest.mock import AsyncMock

import pytest

from homespace_ai.application import renter_search_state as rs
from homespace_ai.application.nearby_search_fallback import alternatives
from homespace_ai.tools.listings import ListingToolError
from tests.unit.listing_fakes import IDS, c, make_assistant, search
from tests.unit.test_named_place_search_workflow import TARGET


@pytest.mark.asyncio
@pytest.mark.parametrize('distance_available', [True, False])
async def test_old_shortlist_remains_an_explicit_alternative_with_current_non_location_filters(distance_available):
    a = make_assistant(search(), IDS[:2])
    criteria = rs.empty_state()
    criteria.update(target=TARGET | {'radiusMeters':2000}, constraints=[c('rent.monthly_amount','lte',9000000)],
                    nearby=[{'group':'EDUCATION','radiusMeters':2000}])
    before = deepcopy(criteria)
    if distance_available:
        a.tools.summaries = [{'listingId':IDS[0], 'enabled':True,
            'target':{'placeId':TARGET['placeId'],'distanceMeters':3500}}]
    else:
        a.tools.nearby = AsyncMock(side_effect=ListingToolError('unavailable'))
    result = await alternatives(a,'fallback',criteria,criteria,IDS[:2])
    assert result.status == 'ANSWERED' and result.listing_ids == IDS[:2]
    assert 'phương án để cân nhắc' in result.answer
    assert 'chưa xác minh được khoảng cách' in result.answer
    if distance_available:
        assert '3,50 km (ngoài bán kính yêu cầu)' in result.answer
    payload = a.tools.payloads[-1]
    assert payload['scopeIds']==IDS[:2] and not payload.get('nearbyAll')
    assert {'field':'rent.monthly_amount','op':'lte','value':'9000000'} in payload['where']['all']
    assert criteria==before and result.listing_context['searchState']['target']==before['target']
    assert result.listing_context['searchState']['nearby']==before['nearby']


@pytest.mark.asyncio
async def test_ineligible_old_listings_are_not_offered_as_alternatives():
    a = make_assistant(search(), [])
    criteria=rs.empty_state() | {'target':TARGET | {'radiusMeters':2000}}
    assert await alternatives(a,'none',criteria,criteria,IDS[:2]) is None
    assert not a.tools.read and not a.tools.nearby_calls


@pytest.mark.asyncio
async def test_empty_target_search_uses_old_shortlist_and_preserves_named_target():
    a = make_assistant(search(), IDS[:2])
    criteria=rs.empty_state() | {'target':TARGET | {'radiusMeters':2000}}
    original=a.tools.search_v2
    async def filtered(payload):
        result=await original(payload)
        if payload.get('nearbyAll'):
            result.update(listingIds=[],total=0)
        return result
    a.tools.search_v2=filtered
    a._base=criteria
    result=await a._search('số 4',[],'fallback-search',criteria,criteria,IDS[:2],{})
    assert result.status=='ANSWERED' and result.listing_ids==IDS[:2]
    assert result.listing_context['searchState']['target']==criteria['target']
