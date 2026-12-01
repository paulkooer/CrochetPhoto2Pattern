"""The design UI must expose gaps and bind downloads to the current inputs."""
import re

import pytest
from streamlit.testing.v1 import AppTest

from app.utils.working_path_export import CHECK_SCOPE

UI = "from app.ui.cardigan_design import render_cardigan_designer\nrender_cardigan_designer()"


def test_no_automatic_generation_and_missing_ribbing_is_explicit():
    app = AppTest.from_string(UI, default_timeout=30).run()
    assert not app.exception and not app.get("download_button")
    app.button(key="cardigan_generate").click().run()
    assert not app.exception
    report = app.session_state["cardigan_design_result"]["report"]
    assert report["stage"] == "hem_blocked"
    assert any("密度" in item.value for item in app.warning)


def test_example_is_generated_and_changed_dimensions_disable_old_downloads():
    app = AppTest.from_string(UI, default_timeout=30).run()
    app.radio(key="cardigan_gauge_mode").set_value("用假设密度查看工程示例").run()
    app.button(key="cardigan_generate").click().run()
    assert not app.exception and not app.error
    stored = app.session_state["cardigan_design_result"]
    assert stored["report"]["stage"] == "integrated_open_cuffs"
    assert stored["plan"]["input_origin"] == "parametric_design"
    assert any(node.label == "查看接线、暂停与收尾" for node in app.expander)
    assert CHECK_SCOPE in [node.value for node in app.caption]
    app.number_input(key="cardigan_neck").set_value(9.0).run()
    assert all(node.proto.disabled for node in app.get("download_button"))
    assert app.session_state["cardigan_design_result"] == stored


def test_pdf_failure_keeps_the_generated_plan(monkeypatch):
    pytest.importorskip("reportlab")

    def fail(_):
        raise ValueError("layout")

    monkeypatch.setattr("app.ui.cardigan_design.export_working_recipe_pdf", fail)
    app = AppTest.from_string(UI, default_timeout=30).run()
    app.radio(key="cardigan_gauge_mode").set_value("用假设密度查看工程示例").run()
    app.button(key="cardigan_generate").click().run()
    plan = app.session_state["cardigan_design_result"]["plan"]
    app.button(key="cardigan_prepare_pdf").click().run()
    assert app.error and not app.exception
    assert app.session_state["cardigan_design_result"]["plan"] == plan


def test_selecting_own_swatch_does_not_relabel_the_example_numbers_as_measurements():
    app = AppTest.from_string(UI, default_timeout=30).run()
    app.radio(key="cardigan_gauge_mode").set_value("填入自己的小样密度").run()
    assert app.number_input(key="cardigan_sc_own_gs").value is None
    assert app.number_input(key="cardigan_hem_own_gr").value is None
    assert app.number_input(key="cardigan_own_hook").value is None
    assert app.button(key="cardigan_generate").disabled
    app.number_input(key="cardigan_own_hook").set_value(2.5).run()
    app.button(key="cardigan_generate").click().run()
    assert not app.exception
    stored = app.session_state["cardigan_design_result"]
    assert stored["report"]["stage"] == "yoke_blocked" and stored["plan"] is None
    assert CHECK_SCOPE not in [node.value for node in app.caption]


def test_own_swatch_hook_is_explicit_and_binds_plan_and_downloads():
    app = AppTest.from_string(UI, default_timeout=30).run()
    app.radio(key="cardigan_gauge_mode").set_value("填入自己的小样密度").run()
    for key, value in (("cardigan_own_hook", 2.5), ("cardigan_sc_own_gs", 26.0),
                       ("cardigan_sc_own_gr", 28.0), ("cardigan_hem_own_gs", 26.0),
                       ("cardigan_hem_own_gr", 26.0), ("cardigan_band_own_gs", 40.0),
                       ("cardigan_band_own_gr", 40.0), ("cardigan_cuff_own_gs", 40.0),
                       ("cardigan_cuff_own_gr", 40.0)):
        app.number_input(key=key).set_value(value)
    app.run()
    app.button(key="cardigan_generate").click().run()
    assert not app.exception and not app.error
    stored = app.session_state["cardigan_design_result"]
    assert stored["report"]["stage"] == "integrated_open_cuffs"
    request = stored["report"]["request"]
    assert request["method"]["hook_mm"] == 2.5
    assert request["dimension_basis"] == "hypothetical"
    assert request["yoke"]["gauge_basis"] == "user_entered_swatch"
    assert stored["plan"]["gauges"]
    assert all(g["hook_mm"] == 2.5 for g in stored["plan"]["gauges"])
    assert any("共用钩针：2.5 mm" in node.value for node in app.caption)
    app.number_input(key="cardigan_own_hook").set_value(2.75).run()
    assert all(node.proto.disabled for node in app.get("download_button"))
    app.number_input(key="cardigan_own_hook").set_value(2.5).run()
    app.radio(key="cardigan_dimension_basis").set_value("用户指定目标尺寸").run()
    assert all(node.proto.disabled for node in app.get("download_button"))
    assert app.session_state["cardigan_design_result"] == stored
    app.button(key="cardigan_generate").click().run()
    regenerated = app.session_state["cardigan_design_result"]["report"]["request"]
    assert regenerated["dimension_basis"] == "user_dimensions"


def test_nondefault_hook_pdf_prints_actual_gauge_and_invalidates_old_bytes(monkeypatch):
    pytest.importorskip("reportlab")
    from reportlab.platypus import Paragraph

    captured = []
    original = Paragraph.__init__

    def record(self, text, *args, **kwargs):
        if isinstance(text, str):
            captured.append(re.sub(r"</?font[^>]*>", "", text))
        original(self, text, *args, **kwargs)

    monkeypatch.setattr(Paragraph, "__init__", record)
    app = AppTest.from_string(UI, default_timeout=30).run()
    app.radio(key="cardigan_gauge_mode").set_value("用假设密度查看工程示例").run()
    app.number_input(key="cardigan_example_hook").set_value(2.5).run()
    app.button(key="cardigan_generate").click().run()
    assert not app.exception and not app.error
    stored = app.session_state["cardigan_design_result"]
    assert stored["report"]["stage"] == "integrated_open_cuffs"
    app.button(key="cardigan_prepare_pdf").click().run()
    assert not app.exception and not app.error
    pdf = app.session_state["cardigan_design_pdf"]
    assert pdf["source"] == stored["source"]
    assert pdf["data"].startswith(b"%PDF-")
    for gauge in stored["plan"]["gauges"]:
        assert any(f"{gauge['method']}：2.5mm；" in text for text in captured)
    assert not any("：3mm；" in text for text in captured)
    app.number_input(key="cardigan_example_hook").set_value(2.75).run()
    downloads = {node.key: node for node in app.get("download_button")}
    assert downloads["cardigan_download_pdf"].proto.disabled
    assert app.button(key="cardigan_prepare_pdf").disabled
    app.button(key="cardigan_generate").click().run()
    assert not app.exception and not app.error
    assert "cardigan_design_pdf" not in app.session_state
    assert all(node.key != "cardigan_download_pdf" for node in app.get("download_button"))


def test_changed_generator_version_keeps_old_view_but_disables_its_downloads(monkeypatch):
    app = AppTest.from_string(UI, default_timeout=30).run()
    app.radio(key="cardigan_gauge_mode").set_value("用假设密度查看工程示例").run()
    app.button(key="cardigan_generate").click().run()
    original = app.session_state["cardigan_design_result"]
    monkeypatch.setattr("app.ui.cardigan_design.CARDIGAN_ENGINE_VERSION", "future-version")
    app.run()
    assert all(node.proto.disabled for node in app.get("download_button"))
    assert app.session_state["cardigan_design_result"] == original
