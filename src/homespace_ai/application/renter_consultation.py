"""One model-produced consultation grounded in the renter's actual circumstances.

It advises and asks; it cannot add predicates or change the saved search.
Listing recommendations and their factual proofs remain in listing_value_advice.
"""
from homespace_ai.application.listing_table import _cell
from homespace_ai.application.vietnamese_text import fold_text
import re


def source_quotes(state):
    profile = state.get('renterProfile') or {}
    quotes = [profile.get('description'), *state.get('needs', []), *state.get('futurePlans', [])]
    return list(dict.fromkeys(q for q in quotes if isinstance(q,str) and q.strip()))[:12]


def validate(raw, quotes):
    if raw is None:
        return None
    if not isinstance(raw,dict) or set(raw) != {'sourceQuotes','note','question'}:
        return None
    sources, note, question = raw['sourceQuotes'], raw['note'], raw['question']
    if (not isinstance(sources,list) or not sources or len(sources)>4
            or any(not isinstance(s,str) or s not in quotes for s in sources)
            or not isinstance(note,str) or not 1 <= len(note.strip()) <= 600
            or re.search(r'\d',note)
            or question is not None and (not isinstance(question,str) or not 1 <= len(question.strip()) <= 240)):
        return None
    if question and re.search(r'^(?:phong|can ho|toa nha|tin|chinh sach|noi quy|gio giac|tien ich|muc do)\b', fold_text(question.strip())):
        question = None  # Do not ask the renter to supply facts about a listing.
    return {'sourceQuotes':sources,'note':note.strip(),'question':question.strip() if question else None}


def parts(advice, state):
    context = (advice or {}).get('contextAdvice')
    if context:
        question = context['question']
        if question in state.get('guidanceAsked',[]):
            question = None
        return _cell(context['note'],limit=600), _cell(question,limit=240) if question else None
    # A failed optional model call must not erase a future circumstance or invent advice.
    if state.get('futurePlans'):
        plans = '; '.join(_cell(p) for p in state['futurePlans'])
        return f'Mình đã ghi nhận kế hoạch: {plans}. Các tin trên được tìm theo nhu cầu hiện tại; mình chưa đánh giá đủ mức phù hợp cho kế hoạch này.', None
    return '', None
