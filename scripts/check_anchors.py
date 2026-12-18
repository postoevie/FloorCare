"""Check whether key troubleshooting anchors survive text extraction."""

import re
import sys

import pymupdf

ANCHORS = {
    "error/fault codes": r"\bE\d{2}\b|fault code|error code|diagnostic code",
    "squeegee": r"squeegee|squidgee",
    "recovery tank": r"recovery tank|dirty water tank",
    "maintenance schedule": r"maintenance|daily check|every \d+ ?h|weekly",
    "battery": r"battery|charger",
    "filter": r"filter|screen",
}


def check(path: str) -> None:
    doc = pymupdf.open(path)
    print("=" * 70)
    print(f"FILE: {path}  ({doc.metadata.get('title')})")
    print("=" * 70)

    hits = {k: [] for k in ANCHORS}
    per_page = []
    for page in doc:
        text = page.get_text()
        per_page.append((page.number + 1, len(text.split()), page.rect.width, page.rect.height))
        for name, pat in ANCHORS.items():
            if re.search(pat, text, re.IGNORECASE):
                hits[name].append(page.number + 1)

    for name, pages in hits.items():
        print(f"  {name:<22} pages: {pages[:12]}  ({len(pages)})")

    print("\n--- page geometry (landscape?) ---")
    landscape = sum(1 for _, _, w, h in per_page if w > h)
    print(f"  landscape pages: {landscape} / {len(per_page)}")

    print("\n--- shortest pages (possible diagram-only) ---")
    for pno, words, w, h in sorted(per_page, key=lambda x: x[1])[:6]:
        print(f"  page {pno}: {words} words, {w:.0f}x{h:.0f}")

    print("\n--- text dump of the most anchor-rich pages ---")
    target = None
    for name in ("error/fault codes", "squeegee", "maintenance schedule"):
        if hits[name]:
            target = hits[name][0]
            print(f"\n>>> anchor '{name}' first on page {target}")
            break
    if target:
        print(doc[target - 1].get_text())
    doc.close()


if __name__ == "__main__":
    for p in sys.argv[1:]:
        check(p)
