"""Startup import of the bundled knowledge/*.md files: one at a time, only what changed."""

import asyncio
from pathlib import Path

import structlog

from homespace_ai.application.use_cases.document_use_cases import DocumentUseCases
from homespace_ai.core.config import get_settings
from homespace_ai.core.database import async_session_maker
from homespace_ai.knowledge.filenames import normalize_filename
from homespace_ai.knowledge.ingestion.parser import MarkdownDocumentParser
from homespace_ai.repositories.document_repo import DocumentRepository
from homespace_ai.repositories.job_repo import JobRepository

logger = structlog.get_logger(__name__)

SEED_DIR = Path("knowledge")  # relative to the service root, /app in the image
PAUSE_SECONDS = 5.0  # breathing room for chat requests between two files
POLL_SECONDS = 2.0
JOB_TIMEOUT_SECONDS = 600.0


def already_known(doc, parsed) -> bool:
    """True when this file content is already a version (so admin edits made later survive restarts).

    Line endings are ignored: the same file uploaded from Windows is CRLF, the one in the image is LF.
    Failed versions do not count, so the next start retries them.
    """
    if doc is None:
        return False
    if doc.status == "ARCHIVED":
        return True

    def key(markdown: str, metadata: dict) -> tuple:
        return (markdown.replace("\r\n", "\n").strip(), metadata.get("title"), metadata.get("visibility"))

    wanted = key(parsed.raw_markdown, parsed.metadata)
    return any(v.status != "FAILED" and key(v.raw_markdown, v.metadata_snapshot) == wanted for v in doc.versions)


async def _wait_for_job(job_id) -> str:
    deadline = asyncio.get_running_loop().time() + JOB_TIMEOUT_SECONDS
    while asyncio.get_running_loop().time() < deadline:
        async with async_session_maker() as session:
            job = await JobRepository(session).get_by_id(job_id)
        if job is None or job.status in ("COMPLETED", "FAILED"):
            return job.status if job else "MISSING"
        await asyncio.sleep(POLL_SECONDS)
    return "TIMEOUT"


async def seed_file(path: Path) -> str:
    """Queue one file and wait until the ingestion worker finishes it. Returns SKIPPED or the job status."""
    settings = get_settings()
    content = path.read_bytes()
    parsed = MarkdownDocumentParser().parse(
        filename=path.name, content=content, max_size_bytes=settings.upload_max_size_bytes
    )
    async with async_session_maker() as session:
        doc = await DocumentRepository(session).get_by_filename(normalize_filename(path.name))
        if already_known(doc, parsed):
            return "SKIPPED"
        result = await DocumentUseCases(session=session, settings=settings).upload_document(
            filename=path.name, content=content, created_by="system-seed"
        )
    return await _wait_for_job(result.job_id)


async def seed_knowledge(directory: Path = SEED_DIR) -> None:
    """Background task: never raises, so a bad file or a database blip cannot stop the service."""
    files = sorted(f for f in directory.glob("*.md") if f.name.lower() != "readme.md")
    for path in files:
        try:
            outcome = await seed_file(path)
        except Exception:
            logger.exception("knowledge_seed_failed", filename=path.name)
            outcome = "ERROR"
        if outcome != "SKIPPED":
            logger.info("knowledge_seed_file", filename=path.name, outcome=outcome)
            await asyncio.sleep(PAUSE_SECONDS)
    logger.info("knowledge_seed_done", files=len(files))
