"""Check docs/reviews/earlier_dec2026/passages.md against the PDF it quotes, page by page.

Every line "- p.N: passage" of the record must stand, after whitespace is collapsed, on page N of
docs/paper/COLM_FinPersona_Bench_Post_Rebuttal.pdf as pdfplumber extracts it at x_tolerance=1, y_tolerance=3, and on
no other page. Read-only. Needs pdfplumber; tools/paper/paper_numbers.py does not, because it reads the record only.

    python tools/paper/earlier_passages.py
"""
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "docs/reviews/earlier_dec2026/passages.md"
PDF = ROOT / "docs/paper/COLM_FinPersona_Bench_Post_Rebuttal.pdf"
SHA256 = "4afa3ecb8e336c316a574aead4ed61343cea3edbb32629717dc4f6f00a10da20"


def main() -> int:
    import pdfplumber
    digest = hashlib.sha256(PDF.read_bytes()).hexdigest()
    if digest != SHA256:
        print(f"the PDF is not the one the record names: sha256 {digest}")
        return 1
    with pdfplumber.open(PDF) as pdf:
        pages = [re.sub(r"\s+", " ", p.extract_text(x_tolerance=1, y_tolerance=3) or "") for p in pdf.pages]
    items = re.findall(r"^- p\.(\d+): (.+)$", RECORD.read_text(encoding="utf-8"), re.M)
    bad = 0
    for page, passage in items:
        found = [i + 1 for i, t in enumerate(pages) if passage.strip() in t]
        if found != [int(page)]:
            bad += 1
            print(f"p.{page}: found on {found or 'no page'}: {passage[:70]}")
    print(f"{len(items) - bad} of {len(items)} passages stand on their page, and on no other")
    return 1 if bad or not items else 0


if __name__ == "__main__":
    sys.exit(main())
