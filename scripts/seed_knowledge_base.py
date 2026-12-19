"""Seed knowledge_base/*.md into the database: one row per "## " entry, section = file name."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from app import db  # noqa: E402


def parse(path: Path) -> list[tuple[str, str]]:
    entries, title, lines = [], None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if title:
                entries.append((title, "\n".join(lines).strip()))
            title, lines = line[3:].strip(), []
        elif title:
            lines.append(line)
    if title:
        entries.append((title, "\n".join(lines).strip()))
    return entries


for path in sorted((ROOT / "knowledge_base").glob("*.md")):
    for title, content in parse(path):
        db.upsert_entry(path.stem, title, content)
        print(f"{path.stem}: {title}")
