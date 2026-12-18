"""Quick PDF extraction quality check for RAG ingestion feasibility."""

import sys

import pymupdf


def inspect(path: str) -> None:
    doc = pymupdf.open(path)
    print("=" * 70)
    print(f"FILE: {path}")
    print(f"pages: {doc.page_count}")
    print(f"metadata: {doc.metadata}")

    total_chars = 0
    empty_pages = []
    for page in doc:
        text = page.get_text()
        chars = len(text.strip())
        total_chars += chars
        if chars == 0:
            empty_pages.append(page.number + 1)

    print(f"total chars: {total_chars}")
    print(f"avg chars/page: {total_chars // max(doc.page_count, 1)}")
    print(f"empty pages ({len(empty_pages)}): {empty_pages[:30]}")

    images = sum(len(page.get_images(full=True)) for page in doc)
    print(f"embedded images: {images}")
    print(f"tables (find_tables) detected on first 10 pages: "
          f"{sum(len(page.find_tables().tables) for page in doc if page.number < 10)}")
    doc.close()


if __name__ == "__main__":
    for p in sys.argv[1:]:
        inspect(p)
