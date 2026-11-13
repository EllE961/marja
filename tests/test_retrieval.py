"""Synthetic corpus, no PDF -- isolates the analyzer seam from PDF parsing."""

from __future__ import annotations

from marja.ingest import Page
from marja.retrieval import ArabicAnalyzer, NaiveAnalyzer, build_index, search

PAGES = [
    Page(1, "يحق للطالب تأجيل الفصل الدراسي لأسباب صحية بموافقة المرشد الأكاديمي"),
    Page(2, "يجب على الطالب تسجيل المقررات الدراسية حسب الخطة المعتمدة"),
    Page(3, "تمنح الجامعة منحة دراسية للطلبة المتفوقين في الرياضيات"),
]


def test_arabic_analyzer_finds_a_prefixed_query_naive_misses():
    arabic_idx = build_index(PAGES, ArabicAnalyzer())
    naive_idx = build_index(PAGES, NaiveAnalyzer())

    hits_arabic = [h.page for h in search(arabic_idx, "وبالتأجيل", k=3)]
    hits_naive = [h.page for h in search(naive_idx, "وبالتأجيل", k=3)]

    assert 1 in hits_arabic
    assert hits_naive == []


def test_naive_still_finds_an_exact_unmodified_token():
    naive_idx = build_index(PAGES, NaiveAnalyzer())
    hits = [h.page for h in search(naive_idx, "الرياضيات", k=3)]
    assert hits == [3]


def test_search_returns_results_sorted_by_score_descending():
    idx = build_index(PAGES, ArabicAnalyzer())
    hits = search(idx, "الطالب المقررات", k=3)
    scores = [h.score for h in hits]
    assert scores == sorted(scores, reverse=True)
