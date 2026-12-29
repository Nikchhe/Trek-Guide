"""Generate vector embeddings for chunks produced by ingest.py."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types

from ingest import ingest_directory, load_env

DEFAULT_BATCH_SIZE = 32


def load_chunks(chunks_path: Path, data_dir: Path) -> list[dict[str, Any]]:
    """Load existing chunks from disk, or run ingestion if missing."""
    if chunks_path.exists():
        return json.loads(chunks_path.read_text(encoding="utf-8"))

    chunk_size = int(os.getenv("CHUNK_SIZE", "800"))
    overlap = int(os.getenv("CHUNK_OVERLAP", "120"))
    chunks = ingest_directory(data_dir, chunk_size=chunk_size, overlap=overlap)
    chunks_path.write_text(
        json.dumps(chunks, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return chunks


def embed_chunks(
    chunks: list[dict[str, Any]],
    model: str,
    api_key: str,
    batch_size: int = DEFAULT_BATCH_SIZE,
    output_dimensionality: int | None = None,
) -> list[dict[str, Any]]:
    """Call Gemini's embedding API in batches and attach vectors to each chunk."""
    client = genai.Client(api_key=api_key)
    config = (
        types.EmbedContentConfig(output_dimensionality=output_dimensionality)
        if output_dimensionality
        else None
    )

    embedded: list[dict[str, Any]] = []
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        texts = [item["text"] for item in batch]

        response = client.models.embed_content(
            model=model,
            contents=texts,
            config=config,
        )

        for item, vector in zip(batch, response.embeddings):
            embedded.append({**item, "embedding": list(vector.values)})

    return embedded


def main() -> None:
    load_env()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key_here":
        raise SystemExit(
            "Set a valid GEMINI_API_KEY in .env before running embed.py."
        )

    model = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")
    data_dir = Path(os.getenv("DATA_DIR", "data"))
    chunks_path = Path(os.getenv("CHUNKS_PATH", "chunks.json"))
    output_path = Path(os.getenv("EMBEDDINGS_PATH", "embeddings.json"))
    dim_env = os.getenv("EMBEDDING_DIMENSIONS", "").strip()
    output_dim = int(dim_env) if dim_env else None

    chunks = load_chunks(chunks_path, data_dir)
    if not chunks:
        raise SystemExit(f"No chunks found in {data_dir}/.")

    embedded = embed_chunks(
        chunks,
        model=model,
        api_key=api_key,
        output_dimensionality=output_dim,
    )
    output_path.write_text(
        json.dumps(embedded, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"Saved {len(embedded)} embeddings (model={model}) to {output_path}")


if __name__ == "__main__":
    main()
