"""PDF -> cited passages.

A page is the unit of retrieval. PyMuPDF extracts justified RTL Arabic text
line-by-line, and lines break mid-sentence (not at sentence boundaries) --
there is no reliable way to recover paragraphs from this layout, so chunking
by paragraph would be guessing. A page is the one boundary the source PDF
genuinely marks, which makes "cited to page N" an exact claim instead of an
approximate one. The cost is a coarser unit than ideal for retrieval; see the
README for why that trade was made instead of hiding it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import fitz

_WHITESPACE = re.compile(r"\s+")

# Cover/blank pages carry no indexable content; anything with real text stays.
MIN_PAGE_CHARS = 100


@dataclass(frozen=True)
class Page:
    number: int  # 1-indexed, matches the printed/PDF page a citation points to
    text: str


def clean(raw: str) -> str:
    return _WHITESPACE.sub(" ", raw).strip()


def load_pdf(path: Path) -> list[Page]:
    doc = fitz.open(path)
    pages = []
    for i in range(doc.page_count):
        text = clean(doc[i].get_text())
        if len(text) >= MIN_PAGE_CHARS:
            pages.append(Page(number=i + 1, text=text))
    return pages
