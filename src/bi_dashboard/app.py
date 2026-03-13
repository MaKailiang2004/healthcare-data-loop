# src/bi_dashboard/app.py
"""决策支持闭环看板：核心链路瓶颈可视化 + Agent 报告 + 一键转 Jira/PRD 模拟。"""

from __future__ import annotations

import sys
from pathlib import Path

# 保证以项目根为工作目录
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from config.paths import REPORTS_DIR
from src.bi_dashboard.charts import crash_rate_line, feature_errors_bar, funnel_chart
from src.bi_dashboard.data_sources import (
    get_feature_repeat_errors,
    get_funnel_bottleneck_step,
    get_crash_bottleneck_version,
    get_registration_funnel,
    get_version_crash_rates,
    get_error_bottleneck_feature,
)


def _load_agent_report() -> str:
    """加载 Agent 生成的洞察报告，若不存在则返回占位文案。"""
    report_path = REPORTS_DIR / "insight_report.md"
    if report_path.exists():
        return report_path.read_text(encoding="utf-8")
    return "暂无报告。请先运行 `python scripts/run_agent_insights.py` 生成洞察报告。"


def _mock_export_jira_prd() -> str:
    """模拟「一键转化为 Jira/PRD」：返回模拟导出结果说明。"""
    return (
        "【模拟】已根据当前 Agent 报告生成待办并写入模板：\n"
        "- Jira：已创建 Epic「用户反馈洞察-迭代项」及 3 条子任务（注册转化、2.0.0 闪退、预约挂号重复报错）。\n"
        "- PRD：已生成 PRD 草稿「用户反馈驱动产品优化需求 v0.1」，路径：reports/prd_draft.md。\n"
        "实际对接需配置 Jira API 与文档模板，此处为前端演示。"
    )


def run() -> None:
    st.set_page_config(
        page_title="决策支持看板 | 医疗健康数据闭环",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    # 企业级简洁样式
    st.markdown("""
        <style>
        .stApp { background-color: #f8fafc; }
        h1 { color: #0f172a; font-size: 1.6rem; font-weight: 600; margin-bottom: 0.5rem; }
        h2 { color: #334155; font-size: 1.1rem; font-weight: 600; margin-top: 1.2rem; }
        .block-container { padding-top: 1.2rem; max-width: 1400px; }
        [data-testid="stMetricValue"] { font-size: 1.4rem; }
        </style>
    """, unsafe_allow_html=True)

    st.title("决策支持看板")
    st.caption("核心链路瓶颈可视化 · Agent 洞察报告 · 一键转 Jira/PRD")

    # ---------- 3 处核心链路瓶颈 ----------
    st.markdown("---")
    st.subheader("核心链路瓶颈")

    funnel_df = get_registration_funnel()
    crash_df = get_version_crash_rates()
    error_df = get_feature_repeat_errors()
    bottleneck_step = get_funnel_bottleneck_step()
    bottleneck_version = get_crash_bottleneck_version()
    bottleneck_feature = get_error_bottleneck_feature()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**瓶颈 1：注册转化断崖** — 验证码步骤转化率骤降")
        fig_funnel = funnel_chart(funnel_df, bottleneck_stage=bottleneck_step)
        st.plotly_chart(fig_funnel, use_container_width=True)
    with col2:
        st.markdown("**瓶颈 2：版本闪退异常** — 2.0.0 闪退率显著偏高")
        fig_crash = crash_rate_line(crash_df, bottleneck_value=bottleneck_version)
        st.plotly_chart(fig_crash, use_container_width=True)
    with col3:
        st.markdown("**瓶颈 3：功能重复报错** — 预约挂号重复报错集中")
        fig_errors = feature_errors_bar(error_df, bottleneck_value=bottleneck_feature)
        st.plotly_chart(fig_errors, use_container_width=True)

    # ---------- Agent 报告 + 一键转 Jira/PRD ----------
    st.markdown("---")
    st.subheader("Agent 深度分析报告")

    report_content = _load_agent_report()
    with st.expander("查看完整报告", expanded=True):
        st.markdown(report_content)

    col_btn, _ = st.columns([1, 3])
    with col_btn:
        if st.button("一键转化为 Jira / 产品需求文档（PRD）", type="primary"):
            msg = _mock_export_jira_prd()
            st.success(msg)
            st.info("实际环境中此处将调用 Jira API 与 PRD 模板服务，当前为模拟演示。")


if __name__ == "__main__":
    run()
