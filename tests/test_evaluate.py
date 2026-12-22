"""Integration test against the real, committed PDF -- guards the headline
result (Arabic-aware retrieval beats naive token matching on queries that use
a different surface form than the one on the page) against regressing silently.
"""

from __future__ import annotations

from pathlib import Path

from marja.eval_set import CONTROL_QUERIES, EVAL_QUERIES
from marja.evaluate import run

PDF = Path(__file__).resolve().parent.parent / "data" / "squ_academic_system.pdf"


def test_run_produces_one_scored_row_per_eval_query():
    result = run(PDF)
    assert len(result["per_query"]) == 13
    for row in result["per_query"]:
        for pipeline in ("arabic", "naive"):
            assert 0.0 <= row[pipeline]["recall@5"] <= 1.0


def test_the_three_controls_are_queries_6_to_8():
    assert {q.query for q in EVAL_QUERIES[5:8]} == CONTROL_QUERIES


def test_arabic_analyzer_beats_naive_on_the_stemming_required_subset():
    result = run(PDF)
    s = result["summary"]["stemming_required_subset"]
    assert s["arabic"]["recall@5"] > s["naive"]["recall@5"]
    assert s["naive"]["recall@5"] < 0.2  # naive is close to blind on these
