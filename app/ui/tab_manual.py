"""Tab 2: manual parameter input (no photo / no API key required)."""
from __future__ import annotations

import logging
import uuid
from dataclasses import asdict

import streamlit as st

from app import software_version
from app.models.crochet_params import CrochetParamsGenerator, PatternGenerationError
from app.models.crochetability import crochetability_advice, require_crochetable
from app.models.gauge import gauge_from_ui
from app.models.geometry import no_photo_geometry
from app.models.sizing import sizing_meta_for_analysis
from app.models.structure_designer import StructureDesigner
from app.schemas import (
    PART_NAMES,
    Difficulty,
    ImageAnalysis,
    PatternParams,
    PatternResult,
    ResultData,
    StructureData,
)
from app.ui.language import difficulty_formatter, option_labels, part_options, t
from app.ui.result_renderer import md_safe, purge_result_state, render_results

logger = logging.getLogger(__name__)

MAX_MANUAL_HEAD_CM = 20.0


def _style_from_session():
    import streamlit as _st

    from app.models.gauge import ShapingStyle

    return ShapingStyle(
        sphere_mode=_st.session_state.get("style_sphere", "ladder"),
        one_piece=bool(_st.session_state.get("style_onepiece", False)),
        skirt_style=_st.session_state.get("style_skirt", "ring"),
        ruffle_hem=bool(_st.session_state.get("style_ruffle", False)),
    )


def _gauge_values():
    import streamlit as st
    return (st.session_state.get("gauge_preset", "classic"),
            st.session_state.get("gauge_st_input"), st.session_state.get("gauge_rw_input"))


def _manual_design(analysis: ImageAnalysis, gauge, style) -> tuple[StructureData, PatternParams]:
    """Structure and params for manual dimensions; the preview uses the same path."""
    structure = StructureDesigner.design_3d_structure(analysis)
    return structure, CrochetParamsGenerator.generate_params(analysis, structure, gauge=gauge, style=style)


def _render_manual_preview(analysis: ImageAnalysis) -> bool:
    """Per-part counts before generation; True keeps the generate button disabled."""
    from app.ui.stitch_preview import preset_option, render_stitch_preview

    gauge, style = gauge_from_ui(*_gauge_values()), _style_from_session()

    def build(head, _ratio, selected_gauge):
        return _manual_design(analysis.model_copy(update={"head_diameter_cm": head}),
                              selected_gauge, style)[1]

    try:
        params = build(analysis.head_diameter_cm, None, gauge)
    except (ValueError, PatternGenerationError) as exc:
        st.warning(t("暂不能生成：{error}", error=md_safe(exc)))
        return True

    def suggest(level):
        advice = crochetability_advice(build, gauge=gauge, level=level,
                                       size=analysis.head_diameter_cm, size_max=MAX_MANUAL_HEAD_CM)
        options = [t("把头部直径提高到 {size:g} cm", size=advice.size)] if advice.size is not None else []
        return options + preset_option(advice)

    return render_stitch_preview(params, suggest)


def _run_pipeline_from_analysis(analysis: ImageAnalysis) -> ResultData:
    """Run structure + param stages given an already-parsed ImageAnalysis.

    手动输入无需 Vision 解析，因此直接用后两个阶段类，不构造
    PipelineOrchestrator（那会连带初始化 ImageParser ）。
    """
    style = _style_from_session()
    gauge = gauge_from_ui(*_gauge_values())
    structure, params = _manual_design(analysis, gauge, style)
    require_crochetable(params)
    # 键集走 PatternResult 单一契约（与照片路径同构；无照片 → 无色带）
    return PatternResult(
        generator_version=software_version(),
        analysis=analysis.model_dump(),
        structure=dict(structure),
        params=dict(params),
        result_id=uuid.uuid4().hex[:12],
        # 顶层密度须是本次实际选用的密度：导入规范化会补上它，缺了它，
        # 未改动的图解新建试钩后会被判为"已改图"。
        gauge=asdict(gauge),
        style={"sphere_mode": style.sphere_mode,
               "one_piece": style.one_piece,
               "skirt_style": style.skirt_style,
               "ruffle_hem": style.ruffle_hem},
        spans_measured=[],
        sizing=sizing_meta_for_analysis(analysis, "manual_dimensions"),
        geometry=no_photo_geometry().model_dump(),
    ).to_result_dict()


def render_tab_manual() -> None:
    st.subheader(t("手动设计玩偶"))
    st.markdown(
        t("<p class='sheet-note'>无需上传照片，填写人物比例、姿态与部件，"
          "就能直接生成专属钩织图解。</p>"),
        unsafe_allow_html=True,
    )

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        m_body_type = st.selectbox(
            t("体型（仅记录）"), ["标准", "瘦", "胖"], key="m_body_type", format_func=option_labels(),
            help=t("仅作为描述保存，不改变尺寸或针数；请用头径和整体高度调整比例。"))
        m_head_d = st.slider(t("头部直径 (cm)"), 4.0, MAX_MANUAL_HEAD_CM, 9.0, 0.5, key="m_head_d")
        m_height = st.slider(t("整体高度 (cm)"), 10.0, 60.0, 18.0, 0.5, key="m_height")
        difficulty_options: tuple[Difficulty, ...] = ("easy", "medium", "hard")
        m_difficulty = st.select_slider(
            t("难度"), options=difficulty_options, value="easy", key="m_difficulty",
            format_func=difficulty_formatter(),
        )

    with col_m2:
        m_pose = st.selectbox(t("姿态"), ["站立", "坐姿", "其他"], key="m_pose", format_func=option_labels())
        m_parts = st.multiselect(
            t("包含部件"),
            list(PART_NAMES),
            default=["头部", "身体"],
            key="m_parts",
            format_func=part_options(),
        )
        m_features = st.text_input(
            t("主要特征（逗号分隔）"),
            "大眼睛, 圆脸, 卡通风格",
            key="m_features",
        )

    analysis = None
    blocked = False
    if m_parts:
        features = [f.strip() for f in m_features.split(",") if f.strip()]
        analysis = ImageAnalysis(
            body_type=m_body_type,
            head_diameter_cm=m_head_d,
            height_cm=m_height,
            main_features=features or ["卡通风格"],
            pose=m_pose,
            difficulty=m_difficulty,
            parts=m_parts,
        )
        blocked = _render_manual_preview(analysis)

    if st.button(t("生成钩织图解"), type="primary",
                 width="stretch", key="btn_manual", disabled=blocked):
        if analysis is None:
            st.warning(t("请至少选择一个部件。"))
        else:
            try:
                with st.spinner(t("生成图解中…")):
                    result = _run_pipeline_from_analysis(analysis)
                # 替换旧结果前清掉它命名空间下的 widget 状态，防累积
                if "manual_result" in st.session_state:
                    purge_result_state(st.session_state.manual_result)
                st.session_state.manual_result = result
                st.success(t("图解已生成"))
            except Exception as e:
                st.error(t("生成失败: {error}", error=md_safe(e)))
                logger.exception("Manual pipeline failed")

    if "manual_result" in st.session_state:
        render_results(st.session_state.manual_result, "manual_result")

    from app.ui.cardigan_design import render_cardigan_designer
    from app.ui.dressed_doll import render_dressed_doll_designer
    from app.ui.working_paths import render_working_path_reader

    render_cardigan_designer()
    render_dressed_doll_designer()
    render_working_path_reader()
