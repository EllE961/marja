"""8 hand-built queries against the real SQU document, each checked by hand.

Gold pages were found independently of either retriever: by substring-searching
the raw, un-normalised page text for the query's bare root (e.g. "تأجيل" is a
substring of "التأجيل", "تأجيله" and "والتأجيل" alike, so a plain substring
search over the root recovers every inflection without needing a stemmer to
define its own ground truth). Queries then use a *different* surface form of
that root than the ones literally on the page -- a different prefix, suffix,
or both -- so a retriever that does not normalise and stem has no exact token
to match against. Two queries (6, 7) deliberately use the bare, unmodified
root as a control: naive token matching can in principle succeed here, and
whether it actually does is part of the result, not assumed.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EvalQuery:
    query: str
    gold_pages: list[int]
    note: str


EVAL_QUERIES: list[EvalQuery] = [
    EvalQuery(
        "والتأجيل", [27, 30, 41, 48, 49],
        "deferral/postponement -- compound prefix و+بال/ال stripped",
    ),
    EvalQuery(
        "وانسحابها", [31, 32],
        "withdrawal -- prefix و + possessive suffix ها stripped",
    ),
    EvalQuery(
        "وللمرشدين", [3, 23, 44],
        "academic advisor -- prefix و+لل + plural suffix ين; "
        "page 3's surface form (مرشديهم) has a 3rd-person-plural possessive "
        "this stemmer's suffix list does not cover, a real, known miss",
    ),
    EvalQuery(
        "بالممانعة", [17],
        "no-objection letter -- rare term, single gold page, prefix بال stripped",
    ),
    EvalQuery(
        "وبالرسوم", [14, 15, 59],
        "fees -- compound prefix و+بال stripped",
    ),
    EvalQuery(
        "امتحان", [6, 9, 18, 26, 38, 39, 50, 51, 52, 54, 57, 58, 59, 60],
        "control: bare root, no affix -- tests whether exact matching alone "
        "already works once hamza/diacritic spelling variants are normalised",
    ),
    EvalQuery(
        "تخرج", [4, 9, 10, 17, 20, 21, 22, 23, 33, 36, 41, 43, 44, 45, 46, 63, 64, 65, 66, 68],
        "control: bare root, no affix, same purpose as above, different word",
    ),
    EvalQuery(
        "امتحانات", [6, 9, 18, 26, 38, 39, 50, 51, 52, 54, 57, 58, 59, 60],
        "plural suffix ات only, no prefix -- also literally present verbatim "
        "on several gold pages, so this one does not discriminate the two "
        "pipelines as sharply as the others; kept and reported as such",
    ),
]
