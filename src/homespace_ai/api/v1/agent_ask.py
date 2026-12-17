import re
import uuid
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from homespace_ai.api.v1.admin_knowledge import get_embedder
from homespace_ai.api.v1.schemas import AppointmentCardItem, AskRequest, AskResponse, CitationItem, ContractCardItem
from homespace_ai.application.use_cases.ask_use_cases import AskUseCases, AskResult
from homespace_ai.application import appointment_context
from homespace_ai.application.use_cases.appointment_ask import AppointmentAsk
from homespace_ai.application.contract_context import classify
from homespace_ai.application.use_cases.contract_ask import ContractAsk
from homespace_ai.application.use_cases.listing_ask import ListingAsk
from homespace_ai.clients.generative import get_generative_client
from homespace_ai.clients.gateway import GatewayApiClient
from homespace_ai.core.api_response import ApiResponse
from homespace_ai.core.config import Settings, get_settings
from homespace_ai.core.database import get_db
from homespace_ai.core.security import UserContext, get_current_user
from homespace_ai.repositories.conversation_repo import get_conversation_repository
from homespace_ai.application.conversation_listing_memory import conversation_memory
from homespace_ai.application.prompt_guard import (
    OFF_TOPIC_REFUSAL_ANSWER,
    check_security_guardrail,
    is_clearly_off_topic,
)
from homespace_ai.application.vietnamese_text import fold_text

router = APIRouter(prefix="/agent", tags=["Agent Ask"])
GREETING_TEXTS = {"chào", "chào bạn", "xin chào", "hi", "hello", "hey", "chào ai", "chào homespace"}


def has_procedural_part(question: str) -> bool:
    """Detect when a listing search question ALSO asks a HomeSpace workflow/policy question."""
    text = fold_text(question)
    if re.search(r"\b(cua toi|cua minh|toi da|minh da)\b", text):
        return False
    platform_topic = re.search(
        r"\b(homespace|ky hop dong|hop dong dien tu|quy trinh|smartca|cach dat coc|cach thanh toan|"
        r"cach dat lich|cach dang tin|huong dan dang tin|huong dan thue|dieu khoan su dung|chinh sach|xac thuc kyc)\b",
        text,
    )
    cue = re.search(
        r"\b(the nao|lam sao|ra sao|buoc nao|nhung buoc|quy trinh|cach|co phai|can gi|o dau|cho hoi|hoi them|huong dan)\b|\?",
        text,
    )
    return bool(platform_topic and cue)


def _extract_procedural_clause(question: str) -> str:
    """Trim leading listing-search clause so RAG embedding focuses on the procedural question."""
    match = re.search(r"(?:,\s*|;\s*|\.\s+)(?:sẵn\s+|tiện(?:\s+thể)?\s+|ngoài ra\s+|mà\s+)?(?:cho\s+(?:mình\s+|tôi\s+|em\s+)?hỏi\s+)?(.+)$", question, re.IGNORECASE)
    if match and has_procedural_part(match.group(1)):
        return match.group(1).strip()
    return question


def is_procedural_question(question: str) -> bool:
    """Keep workflow and platform-knowledge questions out of live listing and personal-record tools."""
    text = fold_text(question)
    # Real listing search / browse / comparison queries must go to ListingAsk.
    # Exclude explicit UI/how-to phrasing like "bộ lọc tìm kiếm" or "trên giao diện".
    if not re.search(r"\b(bo loc tim kiem|tren giao dien|lam sao de|can lam gi)\b", text):
        if re.search(r"\b(tim|kiem phong|kiem nha|kiem cho|can thue|muon thue|so sanh|con phong|phong nao|nha nao)\b", text):
            return False
    topic = re.search(
        r"\b(homespace|tro ly ai|duyet|kiem duyet|luot dang|bo loc|yeu thich|lich xem|gio xem|yeu cau thue|"
        r"chuyen khoan|chung tu|hoa don|hop dong|phu luc|smartca|ky du|nut ky|mat khau|ho so|"
        r"goi hoi vien|hoi vien|bien nhan|nang cap goi|mua goi|cac goi|ekyc|kyc|cccd|xac minh|xac thuc|"
        r"blockchain|bang chung|bang dieu khien|chu nha|nguoi thue|dang tin|tin dang|chi nhanh|toa nha|"
        r"tien coc|thu coc|hoan coc|khau tru coc|hoan tien|thanh toan|tra nha|giao dich thue|chap thuan|"
        r"tai khoan|ngan hang|email|trung tam tro giup|lien he ho tro|tinh/thanh|phuong/xa|huong dan|"
        r"khach chua dang nhap|thue phong nay)\b",
        text,
    )
    procedure = re.search(
        r"\b(la gi|danh cho|ho tro gi|lam duoc gi|tu quyet dinh|neu|khi|vi sao|tai sao|lam sao|the nao|"
        r"nhu the nao|ra sao|o dau|khi nao|luc nao|bao nhieu|co phai|co nghia|nghia la|co the|co tu|"
        r"co ap dung|thi sao|dieu gi|buoc nao|nhung buoc|can tu|can gi|can da|can lam gi|phai lam gi|"
        r"phai dien gi|thay gi|khac nhau|gom nhung|xem va tai|duoc bao ve|duoc phat hanh|duoc hoan|"
        r"duoc tao|duoc kiem duyet|co the tat|luon duoc gui|de xem tin|de dung|de luu|de dat|de doi|"
        r"de xac minh|de ky|de gia han|de cham dut|de huy|de bao|de tro thanh|de duyet|de mua|"
        r"de dang ky|de them|nen doc)\b",
        text,
    )
    # A status query about the caller's own record belongs to the authenticated tools,
    # whereas general platform/KYC/privacy questions mentioning "của tôi" still belong to RAG.
    personal_status = re.search(
        r"\b(?:hop dong|lich hen|lich xem|yeu cau thue|hoa don|giao dich)\b.{0,25}\b(?:cua toi|cua minh)\b|"
        r"\b(?:cua toi|cua minh)\b.{0,25}\b(?:da ky|ky chua|duoc duyet|duyet chua|het han|con bao lau|"
        r"den ngay|trang thai|bao nhieu|xac nhan chua|sap toi)\b|"
        r"\b(?:toi da|minh da)\s+(?:chuyen|dat|gui|ky|thanh toan)\b.{0,30}\b(?:chua|nhan chua|duoc chua)\b",
        text,
    )
    return bool(topic and procedure and not personal_status)


@router.post(
    "/ask",
    response_model=ApiResponse[AskResponse],
)
async def ask_agent(
    body: AskRequest,
    request: Request,
    user: UserContext = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
    embedder=Depends(get_embedder),
) -> ApiResponse[AskResponse]:
    """Answer with role-scoped HomeSpace knowledge, or general help for ADMIN.
    """
    question = body.effective_question
    if not question:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Question must not be empty.",
        )

    conversation_id = body.effective_conversation_id
    conversation_repository = None
    history: list[dict[str, Any]] = []
    search_state = None
    if conversation_id:
        conversation_repository = get_conversation_repository()
        conversation = await conversation_repository.get(user.user_id, conversation_id)
        if conversation is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
        # Criteria survive beyond the eight-message prompt window; they belong to this owner's conversation only.
        memory = conversation_memory(conversation)
        search_state, history = memory.state, memory.history
        saved = await conversation_repository.append_message(
            user.user_id, conversation_id, role="user", content=question
        )
        if not saved:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found.",
            )

    result = await generate_answer(question, history, request, user, session, settings, embedder, conversation_id,
                                   search_state=search_state)

    if conversation_repository is not None:
        await conversation_repository.append_message(
            user.user_id, conversation_id, role="assistant",
            content=stored_answer(result), status=result.status,
            listing_context=result.listing_context,
            listing_ids=result.listing_ids,
            listing_positions=result.listing_positions,
            contract_context=result.contract_context, contract_cards=result.contract_cards,
            appointment_context=result.appointment_context, appointment_cards=result.appointment_cards,
            data_sources=result.data_sources,
            suggested_questions=result.suggested_questions,
            answer_context=result.answer_context,
        )
    return public_answer(result)


def stored_answer(result: AskResult) -> str:
    # Keep references/preferences, not a permanent second copy of expiring provider facts in Mongo/JWT.
    pending = (((result.listing_context or {}).get("searchState") or {}).get("pending") or {})
    if pending.get("type") == "TARGET":
        # A resolver clarification is the next action, not a rendered nearby evidence table.
        # Candidate references are already part of this conversation's validated search state.
        return result.answer
    if "CORE_NEARBY" in result.data_sources:
        return "Đã đối chiếu tiện ích xung quanh của nhóm phòng. Hỏi lại để đọc dữ liệu mới nhất; thông tin địa điểm không được lưu cố định trong lịch sử."
    return result.answer


async def generate_answer(
    question: str, history: list[dict[str, Any]], request: Request, user: UserContext,
    session: AsyncSession, settings: Settings, embedder, conversation_id: str | None = None,
    search_state: dict[str, Any] | None = None,
) -> AskResult:
    """Shared pipeline; persistence is explicitly handled by each caller."""
    from homespace_ai.application.conversation_guidance import finish
    generative_client = get_generative_client(settings)
    use_cases = AskUseCases(session=session, settings=settings, embedder=embedder,
                            generative_client=generative_client)
    request_id = str(uuid.uuid4())
    security_refusal = check_security_guardrail(question)
    if security_refusal is not None:
        return finish(
            AskResult(
                answer=security_refusal,
                status="OUT_OF_SCOPE",
                citations=[],
                request_id=request_id,
            ),
            question,
            history,
            "KNOWLEDGE",
        )
    if is_clearly_off_topic(question):
        return finish(
            AskResult(
                answer=OFF_TOPIC_REFUSAL_ANSWER,
                status="OUT_OF_SCOPE",
                citations=[],
                request_id=request_id,
            ),
            question,
            history,
            "KNOWLEDGE",
        )
    is_admin = (user.role or "").upper() == "ADMIN" or any(
        authority.upper() in {"ADMIN", "ROLE_ADMIN"} for authority in user.authorities
    )
    result = None
    is_guest = user.user_id.startswith("guest:")
    if appointment_context.is_booking_guidance(question):
        # Asking how to book is a knowledge question, even after a room recommendation or an
        # empty personal-appointment result. Never require a day, KYC or an account lookup here.
        result = await use_cases.ask(
            question=question, user_role="USER", user_name=user.name, locale="vi-VN",
            conversation_id=conversation_id, request_id=request_id)
        references = appointment_context.listing_references(history)
        if references:
            result.listing_context = dict(references)
        result.data_sources = ["RAG"]
        return finish(result, question, history, "KNOWLEDGE")
    if is_procedural_question(question):
        result = await use_cases.ask(
            question=question, user_role="ADMIN" if is_admin else "USER", user_name=user.name,
            locale="vi-VN", conversation_id=conversation_id, request_id=request_id)
        result.data_sources = ["RAG"]
        return finish(result, question, history, "KNOWLEDGE")
    if question.strip().lower().strip(" .!?…") not in GREETING_TEXTS and appointment_context.classify(question, history) is not None:
        # Viewing appointments come first: the old personal-data regex in RAG must never answer these, and the
        # Contract module must not capture ordinary appointment words.
        gateway = getattr(request.app.state, "gateway_client", None)
        temporary_gateway = gateway is None
        if gateway is None:
            gateway = GatewayApiClient(str(settings.gateway_base_url), settings.gateway_request_timeout_seconds)

        async def appointment_guidance(general_question: str) -> AskResult:
            return await use_cases.ask(question=general_question, user_role="USER", user_name=None,
                                       locale="vi-VN", conversation_id=conversation_id, request_id=request_id)

        try:
            result = await AppointmentAsk(settings, generative_client, gateway, request, is_guest=is_guest,
                                          rag=appointment_guidance).try_answer(question, history, request_id)
        finally:
            if temporary_gateway:
                await gateway.aclose()
        if result is not None:
            return result
    if question.strip().lower().strip(" .!?…") not in GREETING_TEXTS and classify(question, history) is not None:
        # The account's own contracts come first: the personal-data regex in RAG must never answer these.
        gateway = getattr(request.app.state, "gateway_client", None)
        temporary_gateway = gateway is None
        if gateway is None:
            gateway = GatewayApiClient(str(settings.gateway_base_url), settings.gateway_request_timeout_seconds)

        async def general_guidance(general_question: str) -> AskResult:
            return await use_cases.ask(question=general_question, user_role="USER", user_name=None,
                                       locale="vi-VN", conversation_id=conversation_id, request_id=request_id)

        try:
            result = await ContractAsk(settings, generative_client, gateway, request, is_guest=is_guest,
                                       rag=general_guidance).try_answer(question, history, request_id)
        finally:
            if temporary_gateway:
                await gateway.aclose()
        if result is not None:
            return result
    if generative_client is not None and question.strip().lower().strip(" .!?…") not in {"chào", "chào bạn", "xin chào", "hi", "hello", "hey", "chào ai", "chào homespace"}:
        gateway = getattr(request.app.state, "gateway_client", None)
        temporary_gateway = gateway is None
        if gateway is None:
            gateway = GatewayApiClient(str(settings.gateway_base_url), settings.gateway_request_timeout_seconds)
        try:
            result = await ListingAsk(settings, generative_client, gateway, request).try_answer(
                question, history, request_id, state=search_state)
        finally:
            if temporary_gateway:
                await gateway.aclose()
        if result is not None and has_procedural_part(question):
            try:
                rag_result = await use_cases.ask(
                    question=_extract_procedural_clause(question),
                    user_role="ADMIN" if is_admin else "USER",
                    user_name=user.name,
                    locale="vi-VN",
                    conversation_id=conversation_id,
                    request_id=request_id,
                )
                if rag_result.status == "ANSWERED" and rag_result.answer:
                    result.answer = f"{result.answer}\n\n---\n\n**Về quy trình trên HomeSpace:**\n\n{rag_result.answer}"
                    if rag_result.citations:
                        result.citations = list(result.citations) + list(rag_result.citations)
                    if "RAG" not in result.data_sources:
                        result.data_sources = list(result.data_sources) + ["RAG"]
            except Exception:
                pass
    if result is None:
        result = await use_cases.ask(
            question=question,
            user_role="ADMIN" if is_admin else "USER",
            user_name=user.name,
            locale="vi-VN",
            conversation_id=conversation_id,
            request_id=request_id,
        )

    return finish(result, question, history)


def public_answer(result: AskResult) -> ApiResponse[AskResponse]:

    citations = [
        CitationItem(
            documentId=c["documentId"],
            version=c["version"],
            title=c["title"],
            heading=c["heading"],
            chunkId=c["chunkId"],
        )
        for c in result.citations
    ]

    return ApiResponse(
        code=1000,
        result=AskResponse(
            answer=result.answer,
            status=result.status,
            citations=citations,
            requestId=result.request_id,
            listingIds=result.listing_ids,
            listingPositions=result.listing_positions,
            contractCards=[ContractCardItem(**card) for card in result.contract_cards],
            appointmentCards=[AppointmentCardItem(**card) for card in result.appointment_cards],
            dataSources=result.data_sources,
            suggestedQuestions=result.suggested_questions,
        ),
    )
