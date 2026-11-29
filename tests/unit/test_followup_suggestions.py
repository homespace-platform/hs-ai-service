"""Rule-based follow-up chips: no model call, no real DB."""
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from homespace_ai.application import renter_guidance
from homespace_ai.application.conversation_guidance import STARTERS, finish
from homespace_ai.application.use_cases.ask_use_cases import AskResult, AskUseCases, question_chips
from homespace_ai.application.contract_context import make_context


def res(status="ANSWERED", **kw):
    return AskResult(answer="x", status=status, citations=[], request_id="r", **kw)


def contract(status="ANSWERED", n=0, **kw):
    ids = [f"00000000-0000-0000-0000-00000000000{i + 1}" for i in range(n)]
    cards = [{"contractId": i, "status": "ACTIVE"} for i in ids]
    return res(status, contract_cards=cards, contract_context=make_context(ids) if ids else make_context([]),
               data_sources=["CORE_CONTRACT"], **kw)


def test_contract_zero_many_and_clarify():
    zero = finish(contract("NO_RESULTS"), "Tôi có hợp đồng nào không?", [], "CONTRACT").suggested_questions
    assert "Hợp đồng thuê được tạo khi nào?" in zero and "Ký hợp đồng bằng VNPT SmartCA thế nào?" in zero
    many = finish(contract(n=3), "Cho tôi danh sách hợp đồng", [], "CONTRACT").suggested_questions
    assert "Hợp đồng nào đang chờ tôi ký?" in many and "Hợp đồng nào sắp hết hạn?" in many
    clarify = finish(contract("NEEDS_CLARIFICATION", n=3), "hợp đồng đó", [], "CONTRACT").suggested_questions
    assert clarify == ["Tôi muốn xem chi tiết hợp đồng thứ nhất.", "Hợp đồng nào sắp hết hạn?"]


def test_appointment_zero_gets_guidance_not_same_question():
    out = finish(res("NO_RESULTS", data_sources=["CORE_APPOINTMENT"]), "Lịch xem nhà của tôi", [], "APPOINTMENT")
    assert out.suggested_questions == ["Làm sao để đặt lịch xem nhà?", "Vì sao tôi không đặt được lịch xem nhà?"]


def test_question_chips_from_headings():
    paths = ["Doc > Làm sao để đặt lịch xem nhà?", "Doc > Bước 2: Chọn giờ", "Doc > Làm sao để hủy lịch xem nhà?",
             "Doc > Vì sao tôi không đặt được lịch xem nhà?", "Doc > " + "Rất dài " * 20 + "?", "Doc > Làm sao để xem tất cả lịch?"]
    chips = question_chips(paths, ["Doc > Làm sao để đặt lịch xem nhà?"], "Vì sao tôi không đặt được lịch xem nhà?")
    assert chips == ["Làm sao để hủy lịch xem nhà?", "Làm sao để xem tất cả lịch?"]


@pytest.mark.asyncio
@pytest.mark.parametrize("role,visibilities", [("USER", ["public"]), ("ADMIN", ["public", "admin"])])
async def test_rag_chips_use_main_document_and_acl(role, visibilities):
    chunk = SimpleNamespace(id="c1", document_id="doc-a", heading_path="T > Mục A?", content="nội dung",
                            chunk_metadata={"title": "T", "version": "1"})
    generative = MagicMock()
    generative.generate_answer = AsyncMock(return_value="Trả lời.\n\nTRÍCH DẪN: [C1]")
    use_cases = AskUseCases(session=None, settings=SimpleNamespace(retrieval_top_k=4, retrieval_min_similarity=0.5),
                            embedder=SimpleNamespace(embed_query=lambda q: [0.0]), generative_client=generative)
    use_cases.chunk_repo = SimpleNamespace(
        search_chunks_hybrid=AsyncMock(return_value=[(chunk, 0.9)]),
        active_heading_paths=AsyncMock(return_value=["T > Mục A?", "T > Mục B?", "T > Mục C"]))
    result = await use_cases.ask("homespace mục A là gì", user_role=role)
    use_cases.chunk_repo.active_heading_paths.assert_awaited_once_with("doc-a", visibilities, "vi-VN")
    assert result.suggested_questions == ["Mục B?"]
    assert generative.generate_answer.await_count == 1  # chips never add a model call
    assert "suggest" not in str(generative.generate_answer.await_args).lower()
    final = finish(result, "homespace mục A là gì", [], "KNOWLEDGE")
    assert final.suggested_questions == ["Mục B?"]


def test_generic_starters_for_greeting_no_evidence_out_of_scope_general():
    for status in ("ANSWERED", "GENERAL_ANSWER", "NO_EVIDENCE", "OUT_OF_SCOPE"):
        assert finish(res(status), "chào", [], "KNOWLEDGE").suggested_questions == STARTERS


def test_not_found_never_repeats_question_but_tool_unavailable_retries():
    nf = finish(res("NOT_FOUND", data_sources=["CORE_CONTRACT"]), "hợp đồng HD-1", [], "CONTRACT")
    assert "hợp đồng HD-1" not in nf.suggested_questions and nf.suggested_questions
    assert finish(res("TOOL_UNAVAILABLE"), "hợp đồng HD-1", [], "CONTRACT").suggested_questions == ["hợp đồng HD-1"]
    assert finish(res("GENERATION_UNAVAILABLE"), "câu hỏi", [], "KNOWLEDGE").suggested_questions == ["câu hỏi"]


def test_listing_missing_slot_chips_are_answers():
    chips = renter_guidance.suggested_questions({}, has_results=False)
    assert "Ngân sách khoảng 3 triệu/tháng" in chips and "Tôi ở 1 người" in chips
    assert not any("dự trù" in c for c in chips)


def test_final_filter_dedupes_drops_long_recent_and_actions():
    long = "a" * 91
    out = finish(res(suggested_questions=["Hợp đồng nào?", "hợp đồng nào", long, "", "Câu hỏi hiện tại?", "Câu cũ?",
                                          "Ký hợp đồng giúp tôi", "Đặt lịch giúp tôi", "Mục D?", "Mục E?", "Mục F?"]),
                 "câu hỏi hiện tại", [{"role": "user", "content": "Câu cũ"}], "KNOWLEDGE")
    assert out.suggested_questions == ["Hợp đồng nào?", "Mục D?", "Mục E?", "Mục F?"]
