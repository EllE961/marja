"""Arabic text normalisation and light stemming, from scratch.

Arabic is a root-and-pattern language: a word like و-ب-ا-ل-ط-ا-ل-ب-ي-ن ("wa-bi-l-tulabyn",
roughly "and for the students") is built by gluing a conjunction, a preposition, a definite
article and a plural suffix onto the root طلب. English Porter stemming (what `sift-rag` uses)
has nothing to say about any of this -- prefixes and suffixes in English don't compound the same
way, and there's no definite article glued onto the front of the word. Two problems, two fixes:

* **Normalisation** collapses spelling variants that are the same word (different hamza seats,
  a final ة written as ه, optional diacritics) so they don't look like different tokens.
* **Light stemming** (Larkey, Ballesteros & Connell, 2002 -- "Light10", a named, published
  prefix/suffix list, not an improvised one) strips the compounding affixes above *without*
  attempting true root extraction, which is unreliable and loses too much for retrieval. Light
  stemming is the standard, published middle ground specifically for Arabic IR.
"""

from __future__ import annotations

import re

# -------------------------------------------------------------------- normalisation

_DIACRITICS = re.compile(r"[ؐ-ًؚ-ٟۖ-ۜ۟-۪ۨ-ٰۭ]")
_TATWEEL = "ـ"
_ALEF_VARIANTS = str.maketrans({"آ": "ا", "أ": "ا", "إ": "ا", "ٱ": "ا"})
_NON_ARABIC_PUNCT = re.compile(r"[،؛؟؟،؛!\"'(){}\[\].,:]")


def normalize(text: str) -> str:
    """Diacritics and tatweel removed; hamza seats on alef unified; ى -> ي; ة kept (see docstring
    of `light_stem` for why ة is handled at the suffix-stripping stage, not here).
    """
    text = _DIACRITICS.sub("", text)
    text = text.replace(_TATWEEL, "")
    text = text.translate(_ALEF_VARIANTS)
    text = text.replace("ى", "ي")  # alef maksura -> ya
    text = text.replace("ؤ", "ء").replace("ئ", "ء")  # hamza on waw/ya -> bare hamza
    return text


def tokenize(text: str) -> list[str]:
    """Normalise, then split on anything that isn't an Arabic letter."""
    text = normalize(_NON_ARABIC_PUNCT.sub(" ", text))
    return [t for t in re.split(r"[^ء-ي]+", text) if t]


# -------------------------------------------------------------------- light stemming (Light10)

# Larkey, Ballesteros & Connell (2002), Table 2. Longest match first within each list; a strip is
# only applied if at least MIN_STEM letters remain, so short words aren't stemmed to nothing.
_PREFIXES = ["بال", "كال", "فال", "وال", "لل", "ال", "و"]
_LIGHT10_SUFFIXES = ["ية", "ين", "ون", "ات", "ها", "ان", "ة", "ه", "ي"]
# Attached possessive pronouns (-هم "their", -كم "your [pl.]", -هن/-كن [fem. pl.], -نا "our") are
# not in the base Light10 table above -- they were the real, measured gap this repo's own eval
# found (see README's "the suffix list has a real, found gap"): "مرشديهم" ("their advisors")
# wasn't reducing to the same stem as "المرشد". Added here as an explicit, documented extension
# beyond the published minimal list, not folded silently into it. The sound masculine plural
# -ين loses its ن before a possessive suffix (مرشدين -> مرشديهم), so the 3-letter combined forms
# must be tried before the bare 2-letter pronoun or "مرشديهم" only loses -هم and stops at
# "مرشدي", one letter short of "مرشد" -- caught by test_arabic.py, not assumed.
_POSSESSIVE_SUFFIXES = ["يهم", "يكم", "يهن", "يكن", "ينا", "هم", "كم", "هن", "كن", "نا"]
_SUFFIXES = _LIGHT10_SUFFIXES[:6] + _POSSESSIVE_SUFFIXES + _LIGHT10_SUFFIXES[6:]
MIN_STEM = 2
MAX_PREFIX_ROUNDS = 2  # و ("and") compounds with a second prefix (وبال, وكال, ...): the paper's
                       # list has no 4-letter entry for every such combination, so two rounds of
                       # single-prefix matching cover the same ground as enumerating them would.


def light_stem(word: str) -> str:
    """One word -> its Light10 stem. Assumes `word` is already normalised Arabic letters only."""
    w = word
    for _ in range(MAX_PREFIX_ROUNDS):
        for p in _PREFIXES:
            if w.startswith(p) and len(w) - len(p) >= MIN_STEM:
                w = w[len(p):]
                break
        else:
            break  # no prefix matched this round -- nothing left to compound, stop early
    for s in _SUFFIXES:
        if w.endswith(s) and len(w) - len(s) >= MIN_STEM:
            w = w[: -len(s)]
            break
    return w


def analyze(text: str) -> list[str]:
    """The full pipeline an index or a query goes through: tokenize, then light-stem every token."""
    return [light_stem(t) for t in tokenize(text)]
