"""Capture current fragment/widget progress only when the user requests a save."""
from __future__ import annotations

import json

import streamlit as st

from app.schemas import ResultData
from app.services.progress_state import capture_progress
from app.ui.language import t
from app.utils.backup import MAX_BACKUP_BYTES
from app.utils.project import MAX_PROJECT_NOTES, project_backup


def _download_project(payload: str, completed: int, revision: str) -> None:
    st.caption(t("已记录 {completed} 个完成圈次及个人备注；图解版本 {revision}。",
                 completed=completed, revision=revision[:12]))
    st.caption(t("这是点击保存时的快照。继续钩织或修改后，请再次点击「保存工程」。"))
    st.download_button(t("下载工程 JSON"), payload, file_name="amigurumi_project.json",
                       mime="application/json", key="download_project_snapshot")


def render_project_save(result: ResultData, slot: str) -> None:
    from app.ui.workspace import live_workspace, notes_key, seed_widget

    rid = result.get("result_id") or slot
    seed_widget(notes_key(rid), live_workspace(result, slot)["notes"])
    with st.expander(t("我的钩织工程"), expanded=False):
        notes = st.text_area(t("个人备注（随工程保存）"), key=notes_key(rid),
                             max_chars=MAX_PROJECT_NOTES, height=100,
                             help=t("可记录针号、线材、暂停位置或返工情况。分享链接和图解备份不包含这些备注。"))
        st.caption(t("工程文件保留每份部件的进度、备注和图解版本；关闭页面前请保存到自己的设备。"
                     "重新打开时，在侧栏「打开已有工作」下的「打开备份图解」上传工程文件。"
                     "撤销历史仅保留在当前会话。"))
        if st.button(t("保存工程（含进度）"), key=f"project_save_{rid}"):
            from app.ui.result_renderer import md_safe

            try:
                data = project_backup(result, capture_progress(result, slot, st.session_state), notes)
                payload = json.dumps(data, ensure_ascii=False, allow_nan=False)
                if len(payload.encode("utf-8")) > MAX_BACKUP_BYTES:
                    raise ValueError(t("工程超过 20 MiB 导入上限，请减少工程内容后再保存"))
            except Exception as exc:
                st.error(t("工程保存失败：{error}", error=md_safe(exc)))
            else:
                # The title is translated per session, so the dialog is created on demand.
                st.dialog(t("下载钩织工程"))(_download_project)(
                    payload, len(data["project_state"]["completed_rounds"]),
                    data["project_state"]["pattern_revision"])
