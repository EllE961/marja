"""Every expected value here was checked by actually running the function first, not guessed --
Arabic is right-to-left and easy to get backwards reasoning about by hand.
"""

from __future__ import annotations

from marja.arabic import analyze, light_stem, normalize, tokenize


def test_normalize_unifies_alef_hamza_variants():
    assert normalize("أحمد") == normalize("إحمد") == normalize("آحمد") == "احمد"


def test_normalize_strips_diacritics():
    assert normalize("الطَّالِبُ") == "الطالب"


def test_normalize_strips_tatweel():
    assert normalize("الطالبـة") == "الطالبة"


def test_tokenize_splits_on_non_arabic_and_punctuation():
    assert tokenize("الطالب، والمدرّس!") == ["الطالب", "والمدرس"]


def test_light_stem_collapses_the_same_word_across_prefixes_and_suffixes():
    """11 real surface forms of the same word (student / students), one definite article away,
    one preposition away, one conjunction-plus-preposition away, singular/plural/feminine/
    possessive -- all should land on the same stem.
    """
    forms = ["الطالب", "للطالب", "وبالطالب", "بالطالب", "طالب", "كالطالب", "والطالب",
             "الطالبة", "الطالبات", "طالبها"]  # fmt: skip
    stems = {light_stem(w) for w in forms}
    assert stems == {"طالب"}, stems


def test_light_stem_collapses_a_second_unrelated_word_family():
    assert light_stem("المدرسين") == light_stem("مدرسون") == "مدرس"


def test_light_stem_does_not_collapse_an_irregular_broken_plural():
    """الطلاب ("the students", broken plural) does not reduce to طالب -- it's a genuinely
    different letter pattern, not an affix. No light stemmer handles this; true root extraction
    would, at the cost of being far less reliable. Documented as a real limitation, not hidden.
    """
    assert light_stem("الطلاب") != light_stem("الطالب")


def test_light_stem_never_erases_a_short_word_to_nothing():
    for w in ["في", "من", "له", "لا", "ما"]:
        assert len(light_stem(w)) >= 1


def test_analyze_is_tokenize_then_stem():
    assert analyze("للطلاب وللطالبات") == [light_stem(w) for w in tokenize("للطلاب وللطالبات")]
