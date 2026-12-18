"""Short customer-facing criteria; the typed predicates remain in search state."""
from decimal import Decimal

from homespace_ai.application.renter_search_state import categories


def lines(state, catalog):
    from homespace_ai.application.use_cases.listing_ask import describe
    if not state:
        return []
    result = []
    location = state.get('location') or {}
    if location.get('ward') or location.get('city'):
        result.append(location.get('ward') or location['city'])
    count = (state.get('context') or {}).get('occupants')
    if count:
        result.append(f'{count} người ở')
    all_constraints = state.get('constraints') or []
    rent_fields = {'rent.monthly_amount','price_amount','cost.fixed_monthly_total'}
    for c in all_constraints:
        if c['field'] in rent_fields and c['op'] in {'lt','lte','gt','gte','eq','approx'}:
            amount = format((Decimal(str(c['value']))/1000000).normalize(),'f')
            prefix = {'lt':'dưới','lte':'tối đa','gt':'trên','gte':'từ','eq':'đúng','approx':'khoảng'}[c['op']]
            label = 'tổng chi phí' if c['field']=='cost.fixed_monthly_total' else 'tiền thuê'
            result.append(f"{label} {prefix} {amount.replace('.', ',')} triệu/tháng")
    allowed = categories(state)
    names = {'ROOM':'phòng trọ','HOUSE':'nhà nguyên căn','APARTMENT':'căn hộ'}
    if allowed and len(allowed)<3:
        result.append(' hoặc '.join(names[c] for c in sorted(allowed) if c in names).capitalize())
    target = state.get('target')
    if target:
        result.append(f"gần {target['name']} trong {target['radiusMeters']/1000:g} km")
    from homespace_ai.application.nearby_table import GROUP_LABELS
    for nearby in state.get('nearby') or []:
        kind = nearby.get('kind')
        label = next((k.get('label') for k in (catalog.kinds if catalog else []) if k['code']==kind),None)
        label = label or GROUP_LABELS.get(nearby.get('group')) or 'tiện ích đã chọn'
        result.append(f"gần {label.lower()} trong {nearby['radiusMeters']/1000:g} km")
    for c in all_constraints:
        if c['field'] == 'street':
            result.append(f"đường {c['value']}")
        elif c['field'] == 'minimum_lease_months':
            months = c['value']
            op = c['op']
            if op in {'lte', 'lt'}:
                result.append(f"thuê tối thiểu không quá {months} tháng")
            elif op == 'eq':
                result.append(f"thuê tối thiểu {months} tháng")
            else:
                result.append(f"thuê tối thiểu từ {months} tháng")
        elif c['field'] == 'available_from':
            raw = str(c['value'])
            parts = raw.split('-')
            shown = f"{parts[2]}/{parts[1]}/{parts[0]}" if len(parts) == 3 else raw
            op = c['op']
            if op in {'lte', 'lt'}:
                result.append(f"nhận nhà trước hoặc trong ngày {shown}")
            elif op == 'eq':
                result.append(f"nhận nhà ngày {shown}")
            else:
                result.append(f"nhận nhà từ ngày {shown}")
        elif c['field'] not in rent_fields | {'category'} and 'max_occupants' not in c['field']:
            result.append(describe(c, catalog))
    return list(dict.fromkeys(result))


