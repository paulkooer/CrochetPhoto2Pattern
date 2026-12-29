"""CrochetPhoto2Pattern — Streamlit entry point.

入口只做四件事：全局配置、侧栏、三个 Tab 的分发、页脚。
各 Tab 的具体 UI 在 app/ui/ 对应模块中，导出工具在 app/utils/。
"""
from __future__ import annotations

import logging

import streamlit as st
from dotenv import load_dotenv

from app import PRODUCT_NAME
from app.ui.design_system import apply_design_system, render_hero
from app.ui.language import init_language, t
from app.ui.sidebar import render_sidebar
from app.ui.tab_grid import render_tab_grid
from app.ui.tab_manual import render_tab_manual
from app.ui.tab_photo import render_tab_photo

load_dotenv()
# 仅在根 logger 尚无 handler 时配置（以库形式 import app.main 时不劫持宿主配置）
if not logging.getLogger().handlers:
    logging.basicConfig(level=logging.INFO, format="%(name)s | %(levelname)s | %(message)s")

st.set_page_config(page_title=PRODUCT_NAME, page_icon="🧶", layout="wide")
apply_design_system()
init_language()
render_hero()

# U8：分享链接载入（?p=<token>）。V3：result_id 必须唯一——固定
# "shared" 会让两次"存入历史"互相覆盖（rid 是历史表主键）
_qp = st.query_params
if "p" in _qp and "result" not in st.session_state:
    import uuid as _uuid

    from app.services.result_logic import import_backup
    from app.utils.share import decode_result
    _decoded = decode_result(_qp["p"])
    _shared = None
    if _decoded:
        # V5：与备份导入同级的校验（坏 token 不进 session）
        try:
            _shared = import_backup(_decoded, _uuid.uuid4().hex[:12])
        except Exception:
            st.error(t("分享链接内容无效或已损坏，无法载入"))
    if _shared:
        _shared["result_id"] = _uuid.uuid4().hex[:12]
        st.session_state["result"] = _shared
        st.info(t("🔗 已通过分享链接载入图解——刷新会丢失，请点结果页「备份完整结果」"
                  "下载到本机保存；「存入历史」仅在部署方开启单用户历史时可用，"
                  "且存在运行 Streamlit 的主机上（默认关闭）。"))

render_sidebar()

tab_photo, tab_manual, tab_grid = st.tabs(
    [t("照片分析（本地）"), t("手动输入"), t("2D 像素网格")]
)
with tab_photo:
    render_tab_photo()
with tab_manual:
    render_tab_manual()
with tab_grid:
    render_tab_grid()

st.divider()
st.caption(t("{product}：本地视觉与规则驱动的立体钩织图解生成器", product=PRODUCT_NAME))
