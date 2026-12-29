"""Display-string translation shared by the UI and headless code.

Simplified Chinese stays the source language: every message is written in Chinese
at its call site and doubles as the catalog key, so the default output cannot
drift from the source text and an untranslated message falls back to Chinese.

Only display strings pass through here. Part names, stitch counts, colours and
notes stored in a pattern are data and keep their saved values in every language.
The language is always an argument (never module state), because one server
process renders sessions in different languages at the same time.
"""
from __future__ import annotations

from typing import Any

from app.i18n.en import MESSAGES as _EN
from app.schemas import PART_LABELS_EN, part_kind_from_name

DEFAULT_LANGUAGE = "zh"
# Each language is listed under its own name so its readers can find it.
LANGUAGES: dict[str, str] = {"zh": "简体中文", "en": "English"}
_CATALOGS: dict[str, dict[str, str]] = {"en": _EN}


def normalize_language(value: object) -> str:
    """A supported language code; anything else falls back to the default."""
    return value if isinstance(value, str) and value in LANGUAGES else DEFAULT_LANGUAGE


def translate(text: Any, lang: str, /, **values: object) -> Any:
    """``text`` in ``lang``, with ``{name}`` fields filled from ``values``.

    Values are inserted as they are and never translated or re-parsed. Non-string
    input is returned unchanged, so legacy records cannot break rendering.
    """
    if not isinstance(text, str):
        return text
    template = _CATALOGS.get(lang, {}).get(text, text)
    return template.format(**values) if values else template


def part_label(name: Any, lang: str) -> Any:
    """Display label for a saved part name; custom names are shown unchanged."""
    kind = part_kind_from_name(name)
    if lang == "en" and kind is not None:
        return PART_LABELS_EN[kind]
    return translate(name, lang) if name == "头身（一体）" else name
