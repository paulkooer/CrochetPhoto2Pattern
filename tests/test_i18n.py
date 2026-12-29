"""English display option: Chinese stays the default, and pattern data never changes."""
import ast
import json
import re
from pathlib import Path
from string import Formatter

import pytest
from streamlit.testing.v1 import AppTest

from app import i18n
from app.i18n.en import MESSAGES
from app.models import stitches
from app.models.crochetability import crochetability_findings, finding_text
from app.models.gauge import PRESET_LABELS
from app.models.sizing import PROPORTION_STYLE_LABELS
from app.schemas import PART_LABELS_EN, PART_LABELS_ZH
from app.services.result_logic import import_backup
from app.ui.language import LANGUAGE_KEY
from app.ui.result_structure import _SHAPE_LABELS
from app.utils.color_labels import _PLACEHOLDER_LABELS
from app.utils.exporters import export_markdown
from app.utils.parade_export import export_parade_report
from tests.test_app_smoke import _mock_result

_REPO = Path(__file__).resolve().parents[1]
_APP = _REPO / "app"
_MAIN = str(_APP / "main.py")
_CJK = re.compile(r"[\u4e00-\u9fff]")
# Panels that are still Chinese; an English label has to quote them as shown.
_QUOTED_CHINESE_UI = ("快速调整尺寸",)


def _sources() -> list[ast.AST]:
    return [ast.parse(path.read_text(encoding="utf-8"))
            for path in sorted(_APP.rglob("*.py")) if path != _APP / "i18n" / "en.py"]


def _translated_literals() -> set[str]:
    """Every literal passed to ``t()`` or ``translate()`` in the application."""
    return {node.args[0].value
            for tree in _sources() for node in ast.walk(tree)
            if isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
            and getattr(node.func, "id", getattr(node.func, "attr", "")) in ("t", "translate")}


def _run(lang: str | None = None, **state) -> AppTest:
    at = AppTest.from_file(_MAIN, default_timeout=60)
    if lang is not None:
        at.session_state[LANGUAGE_KEY] = lang
    for key, value in state.items():
        at.session_state[key] = value
    at.run()
    assert not at.exception
    return at


def _generated(lang: str) -> AppTest:
    at = _run(lang)
    at.multiselect(key="m_parts").set_value(list(PART_LABELS_ZH.values())).run()
    at.button(key="btn_manual").click().run()
    assert not at.exception
    return at


def _download_labels(at: AppTest) -> list[str]:
    return [button.proto.label for button in at.get("download_button")]


# ── Catalog ─────────────────────────────────────────────────────────────────


def test_every_translated_call_has_an_english_entry():
    used = _translated_literals()
    assert len(used) > 300
    assert not used - set(MESSAGES)


def test_catalog_has_no_entry_the_application_no_longer_contains():
    literals = {node.value for tree in _sources() for node in ast.walk(tree)
                if isinstance(node, ast.Constant) and isinstance(node.value, str)}
    assert not set(MESSAGES) - literals


@pytest.mark.parametrize("labels", [
    PRESET_LABELS, PROPORTION_STYLE_LABELS, _SHAPE_LABELS, _PLACEHOLDER_LABELS,
    {name: getattr(stitches, name)
     for name in ("STITCH_LEGEND_ZH", "ROUND_WORKING_GUIDANCE", "PLACEMENT_GUIDANCE")},
])
def test_shared_label_tables_are_fully_translated(labels):
    assert not set(labels.values()) - set(MESSAGES)


def test_english_entries_keep_fields_and_contain_no_chinese():
    def fields(text):
        return sorted({(name, spec) for _, name, spec, _ in Formatter().parse(text) if name})

    for source, english in MESSAGES.items():
        assert fields(source) == fields(english), source
        for quoted in _QUOTED_CHINESE_UI:
            english = english.replace(quoted, "")
        assert not _CJK.search(english), source


# ── Lookup rules ────────────────────────────────────────────────────────────


def test_chinese_is_the_source_text_and_the_fallback():
    assert i18n.DEFAULT_LANGUAGE == "zh"
    for source in MESSAGES:
        assert i18n.translate(source, "zh") is source
    assert i18n.translate("目录中没有的文字", "en") == "目录中没有的文字"
    for unknown in (None, "", "fr", "EN", 3, ["en"]):
        assert i18n.normalize_language(unknown) == "zh"


def test_values_are_inserted_verbatim():
    hostile = "{0} {error} 头部"
    assert i18n.translate("生成失败: {error}", "en", error=hostile) == f"Generation failed: {hostile}"
    assert i18n.translate("生成失败: {error}", "zh", error=hostile) == f"生成失败: {hostile}"
    assert i18n.translate(None, "en") is None


def test_only_canonical_part_names_are_relabelled():
    for kind, name in PART_LABELS_ZH.items():
        assert i18n.part_label(name, "zh") == name
        assert i18n.part_label(name, "en") == PART_LABELS_EN[kind]
    for custom in ("头部 copy2", "翅膀", "head", None):
        assert i18n.part_label(custom, "en") == custom


@pytest.mark.parametrize(("name", "peak", "message", "english"), [
    ("头部", 12, "头部最宽一圈只有 12 针，低于 18 针下限，钩不出球形，也装不下安全眼",
     "Head: the widest round has only 12 sts, below the minimum of 18; "
     "too small to form a ball or hold safety eyes"),
    ("身体", 20, "身体最宽一圈只有 20 针，少于真实图解常见的 24 针，成品会很小，建议先钩小样核对",
     "Body: the widest round has only 20 sts, fewer than the 24 usual in real patterns. "
     "The piece will be very small; crochet a swatch first"),
    ("头身（一体）", 12, "头身一体件的头部段最宽一圈只有 12 针，低于 18 针下限，钩不出球形，也装不下安全眼",
     "Head section of the one-piece: the widest round has only 12 sts, below the minimum of 18; "
     "too small to form a ball or hold safety eyes"),
    ("手臂", 6, "手臂是 6 针细管，起针后基本不加针直钩，适合细长部件",
     "Arms: a thin tube of 6 sts, worked straight with almost no increases; suited to slender parts"),
    ("耳朵", 6, "耳朵只有 6 针，是约两圈的小凸起", "Ears: only 6 sts, a small bump of about two rounds"),
])
def test_crochetability_findings_keep_chinese_message_and_gain_english(name, peak, message, english):
    finding, = crochetability_findings({"parts": [{"name": name, "rounds": [{"stitches": peak}]}]})
    assert finding.message == finding_text(finding, "zh") == message
    assert finding_text(finding, "en") == english


# ── Default interface ───────────────────────────────────────────────────────


def test_default_interface_is_chinese():
    at = _run(result=_mock_result("i18n-default"))
    assert at.selectbox(key=LANGUAGE_KEY).value == "zh"
    assert [tab.label for tab in at.tabs][:3] == ["照片分析（本地）", "手动输入", "2D 像素网格"]
    assert at.sidebar.header[0].value == "创作设置"
    assert at.button(key="btn_manual").label == "生成钩织图解"
    assert at.multiselect(key="m_parts").options == list(PART_LABELS_ZH.values())
    assert _download_labels(at)[:3] == ["备份完整结果", "下载 JSON", "下载 Markdown 图解"]
    assert at.button(key="all_i18n-default_头部").label == "全部完成"
    headings = " ".join(m.value for m in at.markdown if "sheet-h__n" in m.value)
    for title in ("人物与比例", "部件结构设计（基础形状）", "钩织参数", "装配说明", "局部修正"):
        assert title in headings
    # The notice about untranslated downloads is for English readers only.
    assert not [c for c in at.caption if c.value.startswith("界面语言不改变图解内容")]


@pytest.mark.parametrize(("query", "expected"), [("en", "en"), ("zh", "zh"), ("fr", "zh")])
def test_lang_query_parameter_sets_only_the_first_language(query, expected):
    at = AppTest.from_file(_MAIN, default_timeout=60)
    at.query_params["lang"] = query
    at.run()
    assert not at.exception
    assert at.selectbox(key=LANGUAGE_KEY).value == expected
    at.selectbox(key=LANGUAGE_KEY).set_value("zh").run()
    assert at.button(key="btn_manual").label == "生成钩织图解"


# ── English path and unchanged pattern data ─────────────────────────────────


def test_english_path_renders_from_entry_to_export():
    at = _generated("en")
    rid = at.session_state["manual_result"]["result_id"]
    assert [tab.label for tab in at.tabs][:3] == [
        "Photo analysis (local)", "Manual input", "2D pixel grid"]
    assert at.sidebar.header[0].value == "Design settings"
    assert at.button(key="btn_manual").label == "Generate crochet pattern"
    assert at.multiselect(key="m_parts").options == list(PART_LABELS_EN.values())
    assert _download_labels(at)[:3] == [
        "Back up complete result", "Download JSON", "Download Markdown pattern"]
    for key, label in ((f"all_{rid}_头部", "Mark all done"), (f"share_{rid}", "Create share link"),
                       (f"pdf_gen_{rid}", "Generate PDF pattern"), (f"hist_save_{rid}", "Save to history"),
                       (f"project_save_{rid}", "Save project (with progress)")):
        assert at.button(key=key).label == label
    headings = " ".join(m.value for m in at.markdown if "sheet-h__n" in m.value)
    for title in ("Figure and proportions", "Part structure (basic shapes)", "Crochet instructions",
                  "Assembly", "Local edits"):
        assert title in headings
    assert any("still in Simplified Chinese" in c.value for c in at.caption)
    assert list(at.dataframe[0].value.columns)[:3] == ["Part", "Quantity", "Shape"]
    # A catalog source text still on screen would mean a call site bypassed translation.
    shown = {el.value for kind in ("caption", "header", "subheader", "success", "warning", "info")
             for el in getattr(at, kind)}
    assert not shown & set(MESSAGES)


def test_language_does_not_change_pattern_or_exports():
    results = {}
    for lang in ("zh", "en"):
        at = _generated(lang)
        result = at.session_state["manual_result"]
        previews = [m.value for m in at.markdown if m.value.startswith("# 🧶 Amigurumi")]
        results[lang] = ({k: v for k, v in result.items() if k != "result_id"}, previews)
    (zh, zh_preview), (en, en_preview) = results["zh"], results["en"]

    assert len(zh["params"]["parts"]) == len(PART_LABELS_ZH)
    counts = [[(r["row"], r["stitches"], r["increase"], r["decrease"]) for r in p["rounds"]]
              for p in zh["params"]["parts"]]
    assert counts == [[(r["row"], r["stitches"], r["increase"], r["decrease"]) for r in p["rounds"]]
                      for p in en["params"]["parts"]]
    # Whole saved result: part names and IDs, notes, structure, gauge, sizing.
    assert json.dumps(zh, ensure_ascii=False) == json.dumps(en, ensure_ascii=False)
    assert zh_preview == en_preview == [export_markdown(zh["params"], zh["analysis"], result=zh)]
    assert export_parade_report(zh).text == export_parade_report(en).text


def test_switching_language_keeps_inputs_result_and_progress():
    at = _run()
    at.slider(key="m_head_d").set_value(10.0).run()
    at.selectbox(key="m_pose").set_value("坐姿").run()
    at.selectbox(key="m_body_type").set_value("胖").run()
    at.select_slider(key="m_difficulty").set_value("medium").run()
    at.select_slider(key="gauge_preset").set_value("dk").run()
    at.select_slider(key="style_sphere").set_value("egg").run()
    at.radio(key="vision_mode").set_value("Mock 演示数据").run()
    at.multiselect(key="m_parts").set_value(["头部", "身体", "耳朵"]).run()
    at.button(key="btn_manual").click().run()
    rid = at.session_state["manual_result"]["result_id"]
    at.button(key=f"all_{rid}_头部").click().run()

    def snapshot():
        assert not at.exception
        inputs = {key: at.session_state[key] for key in (
            "m_head_d", "m_pose", "m_body_type", "m_difficulty", "gauge_preset", "style_sphere",
            "style_skirt", "vision_mode", "m_parts", f"import_source_{rid}")}
        progress = {c.key: c.value for c in at.checkbox if c.key and c.key.startswith("chk_")}
        return inputs, progress, json.dumps(at.session_state["manual_result"], ensure_ascii=False)

    before = snapshot()
    assert before[0]["m_pose"] == "坐姿" and before[0]["gauge_preset"] == "dk"
    assert any(before[1].values())
    # Both directions, with a further rerun: the values must survive as stored values.
    for lang, label in (("en", "Generate crochet pattern"), ("zh", "生成钩织图解")):
        at.selectbox(key=LANGUAGE_KEY).set_value(lang).run()
        assert at.button(key="btn_manual").label == label
        assert snapshot() == before
        # Browsers keep the old label unless the server sends the relabelled value.
        for widget in (at.select_slider(key="gauge_preset"), at.select_slider(key="m_difficulty"),
                       at.selectbox(key="m_pose"), at.multiselect(key="m_parts"),
                       at.radio(key="vision_mode")):
            assert widget.proto.set_value, widget.key
        at.run()
        assert snapshot() == before
    # The language is a view setting: it is not written into the saved result.
    assert LANGUAGE_KEY not in import_backup(at.session_state["manual_result"], "copy")


def test_widgets_with_translated_options_are_carried_across_a_switch():
    from app.ui.language import TRANSLATED_OPTION_KEYS

    formatters = {"option_labels", "part_options", "difficulty_formatter", "label_part", "t"}
    checked = 0
    for tree in _sources():
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            keywords = {k.arg: k.value for k in node.keywords}
            names = {n.id for n in ast.walk(keywords.get("format_func") or ast.Pass())
                     if isinstance(n, ast.Name)}
            if not names & formatters:
                continue
            key = keywords["key"]
            if isinstance(key, ast.Name):  # source_key / parts_key, assigned a few lines above
                assert key.id in ("source_key", "parts_key")
            else:
                text = key.value if isinstance(key, ast.Constant) else key.values[0].value
                assert text.startswith(TRANSLATED_OPTION_KEYS), text
            checked += 1
    assert checked >= 13
