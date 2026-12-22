"""Run the 13-query eval set against both analyzers and save it.

    python -m marja.evaluate --pdf data/squ_academic_system.pdf --out results/eval.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from marja.eval_set import CONTROL_QUERIES, EVAL_QUERIES, EvalQuery
from marja.ingest import load_pdf
from marja.retrieval import ArabicAnalyzer, NaiveAnalyzer, build_index, search


def reciprocal_rank(hits: list[int], gold: list[int]) -> float:
    gold_set = set(gold)
    for rank, page in enumerate(hits, start=1):
        if page in gold_set:
            return 1.0 / rank
    return 0.0


def recall_at_k(hits: list[int], gold: list[int]) -> float:
    return len(set(hits) & set(gold)) / len(gold)


def score_query(index, q: EvalQuery, k: int = 5) -> dict:
    hits = [h.page for h in search(index, q.query, k=k)]
    return {
        "hits": hits,
        "recall@5": recall_at_k(hits, q.gold_pages),
        "mrr": reciprocal_rank(hits, q.gold_pages),
    }


def run(pdf_path: Path, k: int = 5) -> dict:
    pages = load_pdf(pdf_path)
    arabic_idx = build_index(pages, ArabicAnalyzer())
    naive_idx = build_index(pages, NaiveAnalyzer())

    per_query = []
    for q in EVAL_QUERIES:
        per_query.append({
            "query": q.query,
            "gold_pages": q.gold_pages,
            "note": q.note,
            "arabic": score_query(arabic_idx, q, k),
            "naive": score_query(naive_idx, q, k),
        })

    def mean(pipeline: str, metric: str, rows: list[dict]) -> float:
        vals = [r[pipeline][metric] for r in rows]
        return sum(vals) / len(vals) if vals else 0.0

    stemming_required = [r for r in per_query if r["query"] not in CONTROL_QUERIES]
    summary = {
        "n_pages": len(pages),
        "n_queries": len(per_query),
        "all_queries": {
            "arabic": {"recall@5": mean("arabic", "recall@5", per_query), "mrr": mean("arabic", "mrr", per_query)},
            "naive": {"recall@5": mean("naive", "recall@5", per_query), "mrr": mean("naive", "mrr", per_query)},
        },
        "stemming_required_subset": {
            "arabic": {
                "recall@5": mean("arabic", "recall@5", stemming_required),
                "mrr": mean("arabic", "mrr", stemming_required),
            },
            "naive": {
                "recall@5": mean("naive", "recall@5", stemming_required),
                "mrr": mean("naive", "mrr", stemming_required),
            },
        },
    }
    return {"per_query": per_query, "summary": summary}


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", default="data/squ_academic_system.pdf")
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--out", default="results/eval.json")
    args = ap.parse_args(argv)

    result = run(Path(args.pdf), args.k)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    s = result["summary"]
    print(f"[evaluate] {s['n_pages']} pages, {s['n_queries']} queries -> {out}")
    print(f"[evaluate] all queries   -- arabic recall@5={s['all_queries']['arabic']['recall@5']:.3f} "
          f"naive recall@5={s['all_queries']['naive']['recall@5']:.3f}")
    print(f"[evaluate] stemming-required -- arabic recall@5={s['stemming_required_subset']['arabic']['recall@5']:.3f} "
          f"naive recall@5={s['stemming_required_subset']['naive']['recall@5']:.3f}")


if __name__ == "__main__":
    main()
