"""生成前针数预览：确认生成之前展示各部件最宽一圈和可钩性提示。"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import streamlit as st

from app.models.crochetability import (
    CrochetabilityAdvice,
    CrochetabilityFinding,
    at_or_above,
    crochetability_findings,
    finding_text,
    widest_rounds,
)
from app.models.gauge import PRESET_LABELS
from app.ui.language import current_language, part_label, t
from app.ui.result_renderer import md_safe


def finding_line(finding: CrochetabilityFinding) -> str:
    return md_safe(finding_text(finding, current_language()))


def preset_option(advice: CrochetabilityAdvice) -> list[str]:
    if not advice.presets:
        return []
    return [t("在侧栏把密度预设改为「{preset}」（更细的线）", preset=t(PRESET_LABELS[advice.presets[0]]))]


def render_stitch_preview(params: Mapping[str, Any], suggest: Callable[[str], list[str]]) -> bool:
    """Show counts and findings; return True when generation must stay disabled.

    ``suggest(level)`` returns the single-change options that clear findings at
    that level. It runs only when something needs attention, because it builds
    several candidate patterns.
    """
    if peaks := widest_rounds(params):
        st.caption(t("生成前预览 · 各部件最宽一圈：")
                   + " · ".join(t("{name} {count} 针",
                                  name=md_safe(part_label(name)), count=count)
                                for name, count in peaks))
    findings = crochetability_findings(params)
    blocking = at_or_above(findings, "block")
    warnings = [f for f in findings if f.level == "warn"]
    notes = [f for f in findings if f.level == "note"]
    options = suggest("block" if blocking else "warn") if blocking or warnings else []
    if blocking:
        st.error(t("⛔ 暂不能生成：") + t("；").join(finding_line(f) for f in blocking) + t("。"))
        if options:
            st.info(t("调整任意一项即可：") + t("；").join(options) + t("。"))
        else:
            st.info(t("在可调范围内找不到能通过的设置；请改用更细的线，或在「手动输入」页直接指定尺寸。"))
    elif warnings:
        st.warning("⚠️ " + t("；").join(finding_line(f) for f in warnings) + t("。"))
        if options:
            st.caption(t("如需达到常见尺寸，可调整任意一项：") + t("；").join(options) + t("。"))
    if notes:
        st.caption("ℹ️ " + t("；").join(finding_line(f) for f in notes) + t("。"))
    return bool(blocking)
