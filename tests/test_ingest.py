from __future__ import annotations

from marja.ingest import clean


def test_clean_collapses_whitespace_and_strips_ends():
    assert clean("  a \n\n b\tc  ") == "a b c"


def test_clean_is_idempotent():
    once = clean(" a \n b ")
    assert clean(once) == once
