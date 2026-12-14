"""Use the cached E5 model and production ranker without a DB, model download or LLM."""
import os
from pathlib import Path
from unittest.mock import AsyncMock
from uuid import uuid4

import numpy as np
import pytest

from homespace_ai.core.config import Settings
from homespace_ai.knowledge.ingestion.chunker import MarkdownChunker
from homespace_ai.knowledge.ingestion.embedder import LocalE5EmbeddingAdapter
from homespace_ai.knowledge.ingestion.parser import MarkdownDocumentParser
from homespace_ai.models.knowledge import KnowledgeChunk
from homespace_ai.repositories.chunk_repo import ChunkRepository


@pytest.fixture(scope="module")
def rental_index():
    if os.getenv("HF_HUB_OFFLINE") != "1":
        pytest.skip("Set HF_HUB_OFFLINE=1 with the pinned E5 snapshot cached locally")
    root = Path(__file__).resolve().parents[2]
    model = root / "models_cache/models--intfloat--multilingual-e5-small/snapshots" / Settings.DEFAULT_E5_REVISION
    if not (model / "model.safetensors").is_file():
        pytest.skip("E5 snapshot missing")
    embedder = LocalE5EmbeddingAdapter(model_id=str(model), cache_dir=str(root / "models_cache"))
    chunker = MarkdownChunker(embedder.tokenizer)
    public = []
    for path in sorted((root / "knowledge").glob("[0-9]*.md")):
        doc = MarkdownDocumentParser().parse(filename=path.name, content=path.read_bytes(), max_size_bytes=1_000_000)
        m = doc.metadata
        items = chunker.chunk_document(m["document_id"], m["version"], m["title"], m["visibility"],
                                       m["locale"], doc.raw_markdown)
        assert items, path
        if m["visibility"] == "public" and m["locale"] == "vi-VN":
            public.extend(items)
    public.sort(key=lambda item: item.token_count)
    vectors = np.vstack([embedder.embed_passages([item.passage_text for item in public[i:i + 2]])
                         for i in range(0, len(public), 2)])
    chunks = [KnowledgeChunk(id=uuid4(), document_id=item.metadata["document_id"], heading_path=item.heading_path,
                             content=item.content, chunk_metadata=item.metadata) for item in public]
    return embedder, chunks, vectors


@pytest.mark.parametrize(("question", "expected_heading"), [
    ("Em đã đưa tiền mặt cho chủ nhà nhưng quên chụp ảnh, làm sao đây?", "Tôi đưa tiền rồi nhưng quên chụp ảnh thì sao?"),
    ("Chủ nhà nhận tiền mặt rồi mà khách thuê chưa báo thì làm gì?", "Chủ nhà đã nhận tiền mặt nhưng khách thuê chưa báo thanh toán thì làm gì?"),
    ("Tôi hoàn cọc cho khách rồi mà người thuê không chịu xác nhận thì sao?", "Tôi là chủ nhà, đã trả cọc nhưng khách không xác nhận?"),
    ("Ký hợp đồng cọc xong mà chưa thấy email có file đính kèm?", "Ký cọc rồi sao chưa thấy file PDF trong email?"),
    ("Khoản đang khiếu nại có bị cộng nợ qua tháng tới không?", "Đang khiếu nại có bị cộng nợ sang tháng sau không?"),
    ("Hai bên muốn in hợp đồng giấy rồi tự quản lý, dừng hóa đơn thế nào?", "Muốn dùng hợp đồng giấy và tự quản lý ngoài HomeSpace thì làm sao?"),
    ("Nếu cả hai không dùng HomeSpace nữa thì hóa đơn tháng có tự dừng không?", "Cả hai bên không dùng HomeSpace nữa có tiếp tục phát hành hóa đơn không?"),
    ("Tôi thắng khiếu nại nhưng vẫn muốn tiếp tục thuê, có được không?", "Tôi thắng khiếu nại mà không muốn chấm dứt?"),
    ("Gửi lại chứng từ có dùng ảnh cũ bị từ chối không?", "Báo sai rồi gửi lại thì có dùng ảnh cũ không?"),
])
async def test_rental_guidance_in_top_five(rental_index, question, expected_heading):
    embedder, chunks, vectors = rental_index
    query = embedder.embed_query(question)
    # E5 normalizes its vectors. Reproduce cosine search in memory, with no lexical boost.
    similarities = vectors @ query
    candidates = [(chunks[i], float(similarities[i])) for i in np.argsort(-similarities)[:20]
                  if similarities[i] >= Settings.model_fields["retrieval_min_similarity"].default]
    repo = ChunkRepository(session=None)
    repo.search_chunks = AsyncMock(return_value=candidates)
    repo.search_chunks_lexical = AsyncMock(return_value=[])
    hits = await repo.search_chunks_hybrid(question, query, allowed_visibilities=["public"], locale="vi-VN")
    assert expected_heading in [chunk.heading_path.split(" > ")[-1] for chunk, _ in hits]
