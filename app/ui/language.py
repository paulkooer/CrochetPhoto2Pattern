"""Interface language of the current session.

The choice is read from session state on every call, so fragments, dialogs and
callbacks — which rerun without executing app/main.py — use it as well.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import streamlit as st

from app import i18n
from app.schemas import difficulty_label as _difficulty_label
from app.utils.color_labels import display_color_name, is_reserved_placeholder

LANGUAGE_KEY = "ui_language"
# Widgets whose option labels are translated, by key or key prefix. The browser sends
# the displayed label back, so their values are carried over when the labels change.
TRANSLATED_OPTION_KEYS = (
    "gauge_preset", "style_sphere", "style_skirt", "vision_mode",
    "m_body_type", "m_difficulty", "m_pose", "m_parts",
    "open_backup_source", "import_source_", "progress_part_",
    "review_subject_", "review_proportion_", "review_parts_",
)


def current_language() -> str:
    return i18n.normalize_language(st.session_state.get(LANGUAGE_KEY))


def t(text: Any, /, **values: object) -> Any:
    """Translate one display string into the session's language."""
    return i18n.translate(text, current_language(), **values)


def part_label(name: Any) -> Any:
    return i18n.part_label(name, current_language())


def difficulty_label(value: str) -> str:
    return _difficulty_label(value, zh=current_language() != "en")


def option_labels(labels: Mapping[str, str] | None = None) -> Callable[[Any], Any]:
    """A ``format_func`` with the language bound now, not when Streamlit calls it.

    Options keep their stored values; ``labels`` maps internal keys to source text.
    """
    lang = current_language()
    return lambda value: i18n.translate(labels[value] if labels is not None else value, lang)


def part_options() -> Callable[[Any], Any]:
    lang = current_language()
    return lambda name: i18n.part_label(name, lang)


def difficulty_formatter() -> Callable[[str], str]:
    zh = current_language() != "en"
    return lambda value: _difficulty_label(value, zh=zh)


def color_label(color: object) -> Any:
    """Yarn colour for display. Only the reserved placeholders have a translation."""
    label = display_color_name(color)
    return t(label) if is_reserved_placeholder(color) else label


def init_language() -> None:
    """Take the first language of a session from ``?lang=``; the picker owns it afterwards."""
    if LANGUAGE_KEY not in st.session_state and "lang" in st.query_params:
        st.session_state[LANGUAGE_KEY] = i18n.normalize_language(st.query_params["lang"])


def _keep_option_values() -> None:
    """Re-set stored values so the relabelled widgets start from them.

    Without this, a label of the previous language matches no option: sliders fall
    back to their default and select boxes would return the label as the value.
    """
    for key in list(st.session_state):
        if str(key).startswith(TRANSLATED_OPTION_KEYS):
            st.session_state[key] = st.session_state[key]


def render_language_picker() -> None:
    st.selectbox("语言 / Language", list(i18n.LANGUAGES), format_func=i18n.LANGUAGES.__getitem__,
                 key=LANGUAGE_KEY, on_change=_keep_option_values)
