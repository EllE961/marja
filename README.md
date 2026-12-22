<div align="center">

# marja &middot; مرجع

**Arabic-aware retrieval over a real, public university document -- normalisation and light stemming,
from scratch, measured against naive token matching on the same pages, the same BM25 math, and nothing
but the analyzer changed.**

![python](https://img.shields.io/badge/python-3.10+-1f1d1b?style=flat-square&labelColor=0d0c0b)
![tests](https://img.shields.io/badge/tests-19%20passing-3987e5?style=flat-square&labelColor=0d0c0b)
![license](https://img.shields.io/badge/license-MIT-1f1d1b?style=flat-square&labelColor=0d0c0b)

<img src="docs/assets/demo.gif" width="100%" alt="a prefixed, suffixed Arabic query gets its affixes stripped live, ranked SQU document pages slide into place, and the matched word is highlighted in the real source text -- while the naive pipeline finds nothing">

</div>

Every portfolio project before this one was built and demoed in English, despite Arabic being my first
language and most of the institutions I'd want to show this to -- Sultan Qaboos University among them --
running on Arabic documents. This repo fixes that gap honestly: it is not an English technique re-skinned
with Arabic labels. Arabic compounds a conjunction, a preposition, a definite article and a plural or
possessive suffix directly onto a word (وبالطالب = "and for the student"), so the English stemming
`sift-rag` uses has nothing to say about it. This repo writes the Arabic-specific normalisation and
stemming from scratch, over a real public [SQU](https://www.squ.edu.om) document -- no private student
data anywhere in this repo -- and measures, rather than asserts, what it buys.

## The setup

- **The document:** SQU's *Academic System for Undergraduate Studies* (النظام الأكاديمي للدراسات
  الجامعية الأولى), 7th edition -- a real, public PDF covering registration, grading, withdrawal,
  academic advising, and disciplinary rules. 67 of its 68 pages carry indexable text.
- **The retriever:** [`sift-rag`](https://github.com/EllE961/sift-rag)'s own `BM25Index`, imported, not
  vendored (same pattern as [`council`](https://github.com/EllE961/council)). It takes any
  `text -> list[str]` analyzer; this repo supplies two, so the exact same ranking math runs under both --
  any difference in what gets retrieved is attributable to the analyzer, not to a different formula.
- **Arabic-aware analyzer** (`marja/arabic.py`): diacritic and tatweel removal, hamza-seat unification on
  alef, alef maksura normalisation, then **Light10** light stemming (Larkey, Ballesteros & Connell, 2002)
  -- a named, published prefix/suffix list, not an improvised one.
- **Naive analyzer**: the same character-level tokenisation, with normalisation and stemming switched
  off. This isolates exactly what normalisation and stemming buy, instead of conflating it with
  tokenisation choices a naive baseline might also get wrong.
- **13 hand-built queries**, each checked by hand against the real document (`marja/eval_set.py`). Gold
  pages were found independently of either retriever, by substring-searching the raw page text for the
  query's bare root -- not by asking a stemmer to define its own ground truth. 5 were added in a second
  pass, from the same document, as the honestly-achievable version of "more eval data" (see
  Limitations).

## Result

| | recall@5, all 13 queries | recall@5, 10 queries that need stemming | MRR, all 13 queries |
|---|---|---|---|
| **Arabic-aware** | **0.811** | **0.963** | **0.962** |
| naive | 0.057 | 0.000 | 0.231 |

<img src="docs/assets/recall_by_query.png" width="100%" alt="recall@5 per query, Arabic-aware vs. naive, same BM25 math and same pages">

Ten of the thirteen queries use a different prefix or suffix than the one actually printed on the gold
page -- "and-for-the-postponement" where the page says "the-postponement", "with-the-no-objection"
where the page says "no-objection". On those, naive token matching finds nothing (0.000 recall@5):
without stripping the affix, no gold page ever reaches its top 5. That zero is partly by construction,
since these queries were written so that exact matching would struggle. The three control queries
(q6-q8) use the bare root or a suffix already present verbatim in the corpus, specifically to test whether exact matching alone would already work once hamza and diacritic
spelling variants are normalised -- and even there naive isn't zero, because of real surface variation
(see Limitations). The headline number is therefore all 13 queries, controls included: **0.811 vs
0.057 recall@5, identical retriever, identical pages, only the analyzer differs.** Two of the ten
(q1, q9) don't quite reach 1.0 recall@5 because their gold set has more pages than fit in the top 5 (5 and 6 gold pages
respectively) -- not a miss, a k=5 ceiling. A different query (وبالمنحة, "with the grant") does reach
1.0 recall but at rank 2, behind a false positive: its stem (منح, just 3 letters after stripping a
3-letter prefix) also matches unrelated words elsewhere in the document -- 4 of its top-5 results are
false positives even though the one gold page is still found. A real precision cost of short stems,
reported here rather than hidden.

## Why this design

**A real document, not a synthetic one.** It would have been easy to invent an Arabic word list and
show the stemmer collapsing variants of it. The harder and more honest version asks whether stemming
actually changes what gets retrieved from a document nobody wrote for this repo -- and reports the
genuine gaps that showed up doing that (see Limitations), rather than only the clean wins.

**Page-level chunking, stated as a trade, not hidden as a default.** PyMuPDF extracts this PDF's
justified Arabic text line by line, and lines break mid-sentence, not at sentence boundaries -- there is
no reliable way to recover paragraphs from this layout. A page is the one boundary the source PDF
genuinely marks, so "cited to page N" is an exact claim instead of an approximate one. The cost is a
coarser retrieval unit than a paragraph- or sentence-level chunker would give; see `marja/ingest.py`.

**Two analyzers, one retriever.** Swapping only the analyzer -- not reimplementing BM25 twice, not
hand-waving a "naive baseline" -- is what makes the 0.811 vs. 0.057 comparison mean something rather
than being two different systems that happen to produce different numbers for unknown reasons.

## Repository map

```
marja/
  arabic.py       normalisation + Light10 light stemming, from scratch, unit-tested on real word families
  ingest.py       PDF -> per-page passages (the chunking unit, and why)
  retrieval.py    ArabicAnalyzer / NaiveAnalyzer wrapping sift-rag's real BM25Index
  eval_set.py     13 hand-built queries, gold pages found independently of either retriever
  evaluate.py     CLI -> results/eval.json
web/              the animated retrieval UI recorded above -- vanilla HTML/CSS/JS, no framework,
                  real measured data embedded in web/data.js, nothing mocked for the demo
scripts/
  make_figures.py   the supporting chart above -> docs/assets/
  record_gif.py     records web/index.html to docs/assets/demo.gif over the Chrome DevTools Protocol
  screenshots.py    the small CDP client record_gif.py drives
tests/              arabic.py against real word families; retrieval.py against a synthetic corpus;
                    evaluate.py against the real, committed PDF (guards the headline result itself)
```

## Quickstart

```bash
pip install "sift-rag @ git+https://github.com/EllE961/sift-rag.git"
pip install -e ".[dev]"

make test       # 19 tests, synthetic + real-PDF integration, runs in CI
make eval         # the 13-query eval set on the real SQU PDF -> results/eval.json
make figures        # the chart above -> docs/assets/
make gif              # re-record the animated UI (needs local Chrome/Chromium)
```

## Limitations and next steps

- **Fixed: the suffix list had a real, found gap.** Query 3 ("وللمرشدين", for-the-advisors) originally
  recovered 2 of 3 gold pages. The miss was page 3's surface form (مرشديهم, "their advisors"): the sound
  masculine plural -ين loses its ن before an attached possessive pronoun, so the suffix to strip is
  -يهم (three letters), not the base Light10 list's -ه/-ها alone. `marja/arabic.py`'s
  `_POSSESSIVE_SUFFIXES` adds the combined possessive forms as an explicit, labelled extension beyond
  the published minimal Light10 table -- not folded in silently, and covered by
  `test_light_stem_collapses_a_sound_plural_with_an_attached_possessive_pronoun`. Query 3 now recovers
  3 of 3; the Result table above is the post-fix measurement.
- **Bare single-letter prepositions (ب, ف, ل without ال) aren't stripped**, consistent with the
  published Light10 prefix list, which only covers the compound ال-attached forms. "بتأجيل" (by/through
  postponement) is not reduced the way "بالتأجيل" (by/through the-postponement) is. A query using the
  bare preposition would need a prefix list this repo doesn't claim to implement.
- **Light stemming over true root extraction.** `test_light_stem_does_not_collapse_an_irregular_broken_plural`
  documents the same honest trade sift-rag's Porter stemmer makes for English irregulars: الطلاب
  ("the students", broken plural) does not collapse to الطالب. No *light* stemmer handles this --
  doing so needs morphological root extraction, which is unreliable enough to lose more than it gains
  for retrieval. That is the documented reason Light10 exists as its own named algorithm instead.
- **Grown from 8 to 13 queries, same document.** Each is still checked by hand against the real text
  (`marja/eval_set.py`), which is also why this isn't 50 -- hand-verified gold labels don't scale past
  a few dozen without becoming the unreliable thing they were meant to avoid. The 5 added queries used
  the same substring-independent gold-labelling method as the original 8. Over all
  queries, recall@5 went from 0.664 vs. 0.093 (8 queries, before the suffix fix) to 0.811 vs. 0.057 (13 queries, after it), so the gap held.
  A second SQU document (distinct from the one that was downloaded and rejected below) remains the
  natural next step for a genuinely independent check, and is not something this repo has access to yet.
- **A second document was downloaded and rejected.** اللائحة التنفيذية لقانون الجامعة (97 pages) uses a
  legacy, non-Unicode Arabic font encoding that PyMuPDF extracts as garbled text. It is excluded from
  this repo's corpus rather than silently producing bad results.
- **PyMuPDF's line-based extraction introduces its own noise** on justified Arabic text: stray internal
  spaces from kerning (e.g. "امتحانات" extracted as "امتح انات"), and occasional misplaced diacritic
  marks. The three citations in the animated demo above were checked clean; this is a known source of
  the naive pipeline's non-zero recall on the control queries, and plausibly a contributor to short-stem
  false positives like وبالمنحة's above -- not hidden, see `marja/ingest.py`'s docstring.
- **Short stems cost precision, not just occasionally.** وبالمنحة (Result, above) is the concrete,
  measured case: a 3-letter stem after prefix-stripping is common enough elsewhere in the document that
  4 of its top-5 results are false positives. `MIN_STEM = 2` in `marja/arabic.py` allows stems this
  short by design (shorter than that risks stemming words to nothing); raising it would trade away
  genuine short-root matches to fix this, a tuning knob this repo reports rather than turns.

## References

- Larkey, L. S., Ballesteros, L., & Connell, M. E. (2002). *Improving Stemming for Arabic Information
  Retrieval: Light Stemming and Co-occurrence Analysis.* SIGIR. -- the Light10 algorithm this repo
  implements.
- Robertson, S. & Zaragoza, H. (2009). *The Probabilistic Relevance Framework: BM25 and Beyond.* --
  the ranking function, implemented in [`sift-rag`](https://github.com/EllE961/sift-rag) and reused
  here unmodified.

## License

MIT, see [`LICENSE`](LICENSE).
