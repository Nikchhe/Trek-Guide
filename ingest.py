"""Load Markdown trek guides from data/ and split them into overlapping chunks."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")


def load_env(env_path: Path = Path(".env")) -> None:
    """Populate os.environ from a .env file without requiring extra packages."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def split_markdown_sections(text: str) -> list[tuple[str, str]]:
    """Split Markdown text into (heading_path, body) pairs."""
    sections: list[tuple[str, str]] = []
    heading_stack: list[str] = []
    buffer: list[str] = []

    def flush() -> None:
        body = "\n".join(buffer).strip()
        if body:
            section_title = " > ".join(heading_stack) if heading_stack else "General"
            sections.append((section_title, body))
        buffer.clear()

    for line in text.splitlines():
        match = HEADING_RE.match(line)
        if match:
            flush()
            level = len(match.group(1))
            title = match.group(2).strip()
            heading_stack = heading_stack[: level - 1]
            heading_stack.append(title)
        else:
            buffer.append(line)

    flush()
    return sections


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    """Split text into overlapping chunks, preferring paragraph/line boundaries."""
    if len(text) <= chunk_size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + chunk_size, len(text))
        if end < len(text):
            split_at = text.rfind("\n", start, end)
            if split_at <= start:
                split_at = text.rfind(" ", start, end)
            if split_at > start:
                end = split_at

        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)

        if end >= len(text):
            break
        start = max(end - overlap, start + 1)

    return chunks


def ingest_directory(
    data_dir: Path,
    chunk_size: int = 800,
    overlap: int = 120,
) -> list[dict[str, Any]]:
    """Read all Markdown files in data_dir and return structured chunk records."""
    if not data_dir.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")

    records: list[dict[str, Any]] = []
    md_files = sorted(data_dir.rglob("*.md"))
    for md_file in md_files:
        raw_text = md_file.read_text(encoding="utf-8")
        source = md_file.relative_to(data_dir).as_posix()
        sections = split_markdown_sections(raw_text)

        chunk_index = 0
        for section, body in sections:
            for piece in chunk_text(body, chunk_size=chunk_size, overlap=overlap):
                records.append(
                    {
                        "id": f"{md_file.stem}-{chunk_index:04d}",
                        "source": source,
                        "section": section,
                        "text": f"{section}\n\n{piece}",
                    }
                )
                chunk_index += 1

    return records


def main() -> None:
    load_env()
    data_dir = Path(os.getenv("DATA_DIR", "data"))
    output_path = Path(os.getenv("CHUNKS_PATH", "chunks.json"))
    chunk_size = int(os.getenv("CHUNK_SIZE", "800"))
    overlap = int(os.getenv("CHUNK_OVERLAP", "120"))

    chunks = ingest_directory(data_dir, chunk_size=chunk_size, overlap=overlap)
    output_path.write_text(
        json.dumps(chunks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Ingested {len(chunks)} chunks from {data_dir}/ into {output_path}")


if __name__ == "__main__":
    main()
