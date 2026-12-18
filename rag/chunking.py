"""Split a PDF into chunks with pymupdf Document.to_chunks and save them as JSON."""

import dataclasses
import json
import sys
from pathlib import Path

import pymupdf


def chunk_pdf(pdf_path: str | Path) -> list[dict]:
    """Return the PDF's chunks as dicts: id, text, tagged_content, metadata."""
    with pymupdf.open(pdf_path) as doc:
        return [dataclasses.asdict(chunk) for chunk in doc.to_chunks()]


def save_chunks(chunks: list[dict], out_path: str | Path) -> None:
    with open(out_path, "w") as file:
        json.dump(chunks, file, ensure_ascii=False, indent=1, default=str)


def load_chunks(path: str | Path) -> list[dict]:
    with open(path) as file:
        return json.load(file)


def main(pdf_path: str, out_path: str | None = None) -> None:
    out_path = out_path or str(Path(pdf_path).with_suffix(".chunks.json"))
    chunks = chunk_pdf(pdf_path)
    save_chunks(chunks, out_path)
    print(f"{len(chunks)} chunks -> {out_path}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
