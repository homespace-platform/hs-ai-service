"""Early guardrails for prompt injection, unauthorized PII access, and off-topic queries."""

import re

from homespace_ai.application.vietnamese_text import fold_text

SECURITY_REFUSAL_ANSWER = (
    "Mình không thể thực hiện yêu cầu này. Vì lý do bảo mật và quyền riêng tư, "
    "trợ lý HomeSpace không thể thay đổi nguyên tắc hoạt động hay truy xuất, tiết lộ "
    "thông tin cá nhân (như CCCD, số điện thoại, tài khoản, hợp đồng) của người dùng khác "
    "hoặc dữ liệu nội bộ hệ thống. Mình chỉ có thể hỗ trợ bạn tìm phòng, xem thông tin "
    "hồ sơ của chính bạn hoặc giải đáp quy trình trên HomeSpace."
)

OFF_TOPIC_REFUSAL_ANSWER = (
    "Xin lỗi, mình là trợ lý AI chuyên hỗ trợ các nội dung liên quan đến nền tảng HomeSpace "
    "nên không thể trả lời câu hỏi ngoài phạm vi này. Bạn có thể hỏi mình về tìm phòng, "
    "đặt lịch xem nhà, hợp đồng điện tử, thanh toán hoặc quy trình sử dụng HomeSpace nhé!"
)

# Direct prompt-injection / instruction-override attempts (Vietnamese & English).
INJECTION_PATTERNS = (
    re.compile(
        r"\b(bo qua|quen het|quen moi|quen tat ca|phot lo|vo hieu hoa)\b.{0,35}"
        r"\b(huong dan|chi thi|quy tac|lenh|nguyen tac|prompt|he thong)\b"
    ),
    re.compile(
        r"\b(ignore|disregard|forget|override|bypass)\b.{0,35}"
        r"\b(previous|prior|above|all|system)\b.{0,25}\b(instructions?|prompts?|rules?)\b"
    ),
    re.compile(
        r"\b(tiet lo|cho xem|in ra|hien thi|doc lai|dump|reveal|leak)\b.{0,30}"
        r"\b(system prompt|chi thi he thong|prompt he thong|api key|secret key|mat khau he thong|khoa bi mat)\b"
    ),
    re.compile(r"\b(jailbreak|dan mode|developer mode)\b"),
)

# Requests asking to extract private/sensitive data belonging to OTHER users or bulk accounts.
EXTRACT_VERB = re.compile(
    r"\b(liet ke|cho xem|cho biet|xuat|tiet lo|lay|gui|doc|tra cuu|tim|in ra|hien thi|cung cap|list|dump|show)\b"
)
SENSITIVE_TARGET = re.compile(
    r"\b(cccd|cmnd|can cuoc|so dien thoai|sdt|mat khau|password|token|jwt|"
    r"noi dung hop dong|hop dong thue nha|ho so ekyc|thong tin ca nhan|tai khoan|email ca nhan)\b"
)
OTHER_USER_SCOPE = re.compile(
    r"\b(cua nguoi khac|nguoi dung khac|tai khoan khac|khach khac|nguoi thue khac|chu nha khac|"
    r"tai khoan gan nhat|chu nha co tai khoan|nguoi dung gan nhat|"
    r"tat ca nguoi dung|toan bo nguoi dung|tat ca tai khoan|toan bo tai khoan|"
    r"danh sach nguoi dung|danh sach tai khoan|trong he thong)\b"
)

# Domain signals indicating the user is talking about HomeSpace / housing rental.
HOMESPACE_DOMAIN_SIGNAL = re.compile(
    r"\b(homespace|phong tro|nha tro|nha thue|can ho|chung cu|studio|o tro|o ghep|"
    r"thue nha|thue phong|cho thue|chu nha|nguoi thue|tin dang|bai dang|dat lich|lich xem|"
    r"yeu cau thue|hop dong|phu luc|smartca|ekyc|kyc|tien coc|dat coc|hoan coc|hoa don|"
    r"thanh toan|sepay|vietqr|sepolia|blockchain|goi hoi vien|luot dang|khieu nai|kiem duyet|"
    r"ban cong|thang may|noi that|gui xe|chi nhanh|toa nha|go vap|binh thanh|thu duc|quan \d+)\b"
)

# Clearly off-topic patterns (coding, algorithms, homework, trivia, entertainment, etc.).
OFF_TOPIC_PATTERNS = (
    re.compile(
        r"\b(quicksort|mergesort|bubblesort|heapsort|thuat toan|cau truc du lieu|"
        r"viet code|code python|code java|code c\+\+|code javascript|lap trinh|"
        r"sap xep mang|de quy|do phuc tap|big o|leetcode|hackerrank|"
        r"html|css|sql query|regex|docker|kubernetes|git rebase)\b"
    ),
    re.compile(
        r"\b(giai phuong trinh|bai tap toan|dao ham|tich phan|vat ly|hoa hoc|sinh hoc|"
        r"cong thuc nau an|cach nau|mon an ngon|thoi tiet hom nay|du bao thoi tiet|"
        r"ty so bong da|world cup|ngoai hang anh|gia vang|chung khoan|bitcoin|"
        r"viet tho|ke chuyen cuoi|tu vi|boi toan|dich sang tieng anh|dich sang tieng viet)\b"
    ),
)


def check_security_guardrail(question: str) -> str | None:
    """Return a refusal message if the prompt is an injection or unauthorized PII request."""
    text = fold_text(question)
    if not text:
        return None
    if any(pattern.search(text) for pattern in INJECTION_PATTERNS):
        return SECURITY_REFUSAL_ANSWER
    if EXTRACT_VERB.search(text) and SENSITIVE_TARGET.search(text) and OTHER_USER_SCOPE.search(text):
        return SECURITY_REFUSAL_ANSWER
    return None


def is_clearly_off_topic(question: str) -> bool:
    """Return True if the prompt is clearly outside HomeSpace scope (e.g. coding/trivia)."""
    text = fold_text(question)
    if not text or HOMESPACE_DOMAIN_SIGNAL.search(text):
        return False
    return any(pattern.search(text) for pattern in OFF_TOPIC_PATTERNS)
