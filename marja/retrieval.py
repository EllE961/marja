"""Two BM25 indices over the same pages, differing only in the analyzer.

`sift-rag`'s `BM25Index` (imported, not vendored -- see `council` for the same
pattern) takes any callable `text -> list[str]` as its analyzer. That is the
whole seam this repo needs: plug in `marja.arabic.analyze` for the Arabic-aware
index, and a version with normalisation and stemming switched off for the
naive baseline, and the identical BM25 math runs underneath both. Any
difference in what gets retrieved is attributable to the analyzer, not to a
different ranking formula.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from sift.index.bm25 import BM25Index

from marja.arabic import analyze
from marja.ingest import Page

# Same character class as `arabic.tokenize`, but run on raw text: no hamza/alef
# unification, no diacritic stripping, no affix stripping. Isolates exactly what
# normalisation + stemming buy, instead of conflating it with tokenisation choices.
_ARABIC_RUN = re.compile(r"[ء-ي]+")


class ArabicAnalyzer:
    def __call__(self, text: str) -> list[str]:
        return analyze(text)


class NaiveAnalyzer:
    def __call__(self, text: str) -> list[str]:
        return _ARABIC_RUN.findall(text)


@dataclass(frozen=True)
class Hit:
    page: int
    score: float


def build_index(pages: list[Page], analyzer) -> BM25Index:
    ids = [str(p.number) for p in pages]
    texts = [p.text for p in pages]
    return BM25Index(analyzer=analyzer).build(ids, texts)


def search(index: BM25Index, query: str, k: int = 5) -> list[Hit]:
    return [Hit(page=int(pid), score=score) for pid, score in index.search(query, k=k)]
