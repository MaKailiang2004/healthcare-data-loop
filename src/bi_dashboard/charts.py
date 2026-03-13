# src/bi_dashboard/charts.py
"""看板图表：漏斗、折线、热力/柱状，统一风格便于复用。"""

from __future__ import annotations

from typing import Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# 企业级配色：主色 + 瓶颈高亮
COLOR_PRIMARY = "#2563eb"
COLOR_SECONDARY = "#64748b"
COLOR_BOTTLENECK = "#dc2626"
COLOR_BG = "#f8fafc"


def funnel_chart(
    df: pd.DataFrame,
    stage_col: str = "环节",
    value_col: str = "人数",
    bottleneck_stage: Optional[str] = None,
) -> go.Figure:
    """漏斗图：阶段与人数，可高亮某一瓶颈环节。"""
    stages = df[stage_col].tolist()
    values = df[value_col].tolist()
    colors = [COLOR_BOTTLENECK if s == bottleneck_stage else COLOR_PRIMARY for s in stages]
    fig = go.Figure(go.Funnel(
        y=stages,
        x=values,
        textinfo="value+percent initial",
        marker={"color": colors},
        connector={"line": {"color": COLOR_SECONDARY, "width": 1}},
    ))
    fig.update_layout(
        margin=dict(l=20, r=20, t=36, b=20),
        paper_bgcolor=COLOR_BG,
        plot_bgcolor=COLOR_BG,
        font=dict(size=12),
        title=dict(text="注册转化漏斗", font=dict(size=16)),
        showlegend=False,
        height=340,
    )
    fig.update_xaxes(gridcolor="rgba(0,0,0,0.06)")
    return fig


def crash_rate_line(
    df: pd.DataFrame,
    x_col: str = "版本",
    rate_col: str = "闪退率",
    bottleneck_value: Optional[str] = None,
) -> go.Figure:
    """折线图：版本 vs 闪退率，可高亮异常版本。"""
    colors = [COLOR_BOTTLENECK if v == bottleneck_value else COLOR_PRIMARY for v in df[x_col]]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df[x_col],
        y=df[rate_col],
        mode="lines+markers",
        line=dict(color=COLOR_PRIMARY, width=2),
        marker=dict(size=10, color=colors, line=dict(width=1, color="white")),
        name="闪退率(%)",
    ))
    fig.update_layout(
        margin=dict(l=20, r=20, t=36, b=20),
        paper_bgcolor=COLOR_BG,
        plot_bgcolor=COLOR_BG,
        font=dict(size=12),
        title=dict(text="各版本闪退率", font=dict(size=16)),
        xaxis_title=x_col,
        yaxis_title="闪退率 (%)",
        height=340,
        showlegend=False,
    )
    fig.update_xaxes(gridcolor="rgba(0,0,0,0.06)")
    fig.update_yaxes(gridcolor="rgba(0,0,0,0.06)")
    return fig


def feature_errors_bar(
    df: pd.DataFrame,
    x_col: str = "功能模块",
    y_col: str = "重复报错次数",
    bottleneck_value: Optional[str] = None,
) -> go.Figure:
    """柱状图：功能模块 vs 重复报错次数，可高亮瓶颈功能。"""
    colors = [COLOR_BOTTLENECK if v == bottleneck_value else COLOR_PRIMARY for v in df[x_col]]
    fig = go.Figure(go.Bar(
        x=df[x_col],
        y=df[y_col],
        marker_color=colors,
        text=df[y_col],
        textposition="outside",
    ))
    fig.update_layout(
        margin=dict(l=20, r=20, t=36, b=80),
        paper_bgcolor=COLOR_BG,
        plot_bgcolor=COLOR_BG,
        font=dict(size=12),
        title=dict(text="各功能重复报错次数", font=dict(size=16)),
        xaxis_title="",
        yaxis_title="重复报错次数",
        height=340,
        showlegend=False,
        xaxis_tickangle=-35,
    )
    fig.update_xaxes(gridcolor="rgba(0,0,0,0.06)")
    fig.update_yaxes(gridcolor="rgba(0,0,0,0.06)")
    return fig
