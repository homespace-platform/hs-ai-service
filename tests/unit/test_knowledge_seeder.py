import asyncio
from pathlib import Path
from types import SimpleNamespace

from homespace_ai.knowledge.ingestion import seeder


def version(markdown, status="ACTIVE", title="T"):
    return SimpleNamespace(raw_markdown=markdown, status=status, metadata_snapshot={"title": title, "visibility": "public"})


PARSED = SimpleNamespace(raw_markdown="a\nb", metadata={"title": "T", "visibility": "public"})


def test_known_content_is_skipped_but_changed_or_failed_is_not():
    doc = lambda *versions, status="APPROVED": SimpleNamespace(status=status, versions=list(versions))
    assert not seeder.already_known(None, PARSED)
    # Admin edited afterwards: the repo content is still an older version, so it must not overwrite the edit.
    assert seeder.already_known(doc(version("admin edit"), version("a\r\nb")), PARSED)
    assert not seeder.already_known(doc(version("old")), PARSED)
    assert not seeder.already_known(doc(version("a\nb", title="Old title")), PARSED)
    assert not seeder.already_known(doc(version("a\nb", status="FAILED")), PARSED)
    assert seeder.already_known(doc(version("old"), status="ARCHIVED"), PARSED)


def test_files_run_in_order_one_at_a_time_and_an_error_does_not_stop_the_rest(tmp_path, monkeypatch):
    for name in ("02-b.md", "01-a.md", "03-c.md", "README.md"):
        (tmp_path / name).write_text("x", encoding="utf-8")
    events = []

    async def fake_seed_file(path: Path) -> str:
        events.append("start " + path.name)
        await asyncio.sleep(0)
        events.append("end " + path.name)
        if path.name == "02-b.md":
            raise RuntimeError("boom")
        return "COMPLETED"

    monkeypatch.setattr(seeder, "seed_file", fake_seed_file)
    monkeypatch.setattr(seeder, "PAUSE_SECONDS", 0)
    asyncio.run(seeder.seed_knowledge(tmp_path))
    assert events == [f"{step} {name}" for name in ("01-a.md", "02-b.md", "03-c.md") for step in ("start", "end")]


def test_every_bundled_file_parses():
    files = [f for f in Path("knowledge").glob("*.md") if f.name != "README.md"]
    assert len(files) >= 23
    for f in files:
        seeder.MarkdownDocumentParser().parse(filename=f.name, content=f.read_bytes(), max_size_bytes=1_048_576)
