"""Explicit street names are address predicates, never administrative units or POI targets."""
import re
import unicodedata

from homespace_ai.application.vietnamese_text import fold_text

_PREFIX = re.compile(r"\b(?:(?:đường|duong)\s+|[đd]\.\s*)", re.IGNORECASE)
_END = re.compile(
    r"[,;!?\n]|\b(?:cho\s+(?:\d+|mot|hai|ba|bon|nam)\s+nguoi|gia|ngan sach|duoi|tren|toi da|"
    r"it nhat|tu\s+\d|tam|khoang|phuong|xa|quan|huyen|thanh pho|tp\.?\s|tinh|hcm|tphcm|"
    r"(?:tai|o)\s+(?=(?:phuong|xa|tp|thanh pho|tinh|hcm|tphcm)\b)|"
    r"co\s+(?:wc|ban cong|thang may|bep|noi that)|khong\s+(?:chung|noi that)|"
    r"va\s+(?:gia|co|cho)|(?:va|hoac|hay|voi)\s+(?:duong|d\.))\b")


_EXCLUDE_PREFIX = re.compile(
    r"\b(?:tranh|tru|ngoai tru|bo qua|dung\s+(?:o|lay|tim|chon)|khong\s+(?:o|lay|muon\s+o|tim\s+o|chon))\s+$"
)
_TRAILING_PARTICLE = re.compile(r"\s+(?:ra|di|nhe|nha|nua|thoi)$")


def street_mentions(question: str) -> list[tuple[str, int, int]]:
    text = unicodedata.normalize("NFC", question)
    folded = fold_text(text)
    found = []
    for prefix in _PREFIX.finditer(text):
        # Do not fold the prefix: 'điều dưỡng' becomes 'dieu duong' but is not a road.
        if re.search(r"\b(?:chi|tieu|huyet|luong|phuong|xa|dac khu)\s+$", folded[:prefix.start()]):
            continue
        if re.match(r"(?:di|truyen|chim|bo)\b", folded[prefix.end():]):
            continue
        end = _END.search(folded, prefix.end())
        stop = end.start() if end else len(text)
        name = text[prefix.end():stop].strip(" .:-")
        particle = _TRAILING_PARTICLE.search(fold_text(name))
        if particle and len(name[:particle.start()].split()) >= 1:
            name = name[:particle.start()].strip(" .:-")
        repeated_count = re.search(r"\s+(\d{1,2})$", name)
        if (repeated_count and not re.search(r"\bso\s+$", fold_text(name[:repeated_count.start()]))
                and re.search(r"\b" + repeated_count[1] + r"\s+nguoi\b", folded[:prefix.start()])):
            name = name[:repeated_count.start()].rstrip()
        if name and len(name) <= 120 and len(name.split()) <= 12:
            found.append((name, prefix.start(), stop))
    return found


def excluded_street_mentions(question: str) -> list[str]:
    """Return street names explicitly excluded by 'tránh đường X và đường Y ra', 'không ở đường X', etc."""
    text = unicodedata.normalize("NFC", question)
    excluded = []
    last_excluded_end: int | None = None
    for name, start, end in street_mentions(text):
        direct = bool(_EXCLUDE_PREFIX.search(fold_text(text[:start])))
        chained = (last_excluded_end is not None
                   and bool(re.match(r"^\s*(?:va|hoac|hay|voi|,)\s*$", fold_text(text[last_excluded_end:start]))))
        if direct or chained:
            excluded.append(name)
            last_excluded_end = end
        else:
            last_excluded_end = None
    return excluded


def administrative_text(question: str) -> str:
    """Keep real ward/city text, mask names embedded in 'đường Hạnh Thông', etc."""
    text = unicodedata.normalize("NFC", question)
    for _, start, end in reversed(street_mentions(text)):
        text = text[:start] + " " * (end - start) + text[end:]
    return text
