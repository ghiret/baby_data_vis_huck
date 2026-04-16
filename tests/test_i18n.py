"""Tests for ``baby_game.i18n``."""

from __future__ import annotations

import pytest

from baby_game.i18n import STRINGS


def test_strings_has_en_and_es() -> None:
    assert set(STRINGS.keys()) == {"en", "es"}


@pytest.mark.parametrize("lang", ["en", "es"])
def test_all_languages_share_keys(lang: str) -> None:
    reference = set(STRINGS["en"].keys())
    assert set(STRINGS[lang].keys()) == reference


@pytest.mark.parametrize("lang", ["en", "es"])
def test_no_empty_translations(lang: str) -> None:
    for k, v in STRINGS[lang].items():
        assert isinstance(v, str), f"{lang}:{k} not a string"
        assert v.strip(), f"{lang}:{k} is empty"


def test_format_placeholders_consistent_ml_gained() -> None:
    # {ml} placeholder must be present in every language
    for lang, table in STRINGS.items():
        assert "{ml}" in table["ml_gained"], f"{lang} missing {{ml}}"


def test_format_placeholders_consistent_weight_change() -> None:
    for lang, table in STRINGS.items():
        msg = table["weight_change"]
        assert "{sign}" in msg, f"{lang} missing {{sign}}"
        assert "{g}" in msg, f"{lang} missing {{g}}"
