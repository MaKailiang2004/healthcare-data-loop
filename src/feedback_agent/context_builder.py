# src/feedback_agent/context_builder.py
"""将主题建模结果与业务统计组装成 Agent 可用的 Context 文本。"""

from __future__ import annotations

from typing import Any, Optional

import pandas as pd

from src.topic_modeling import TopicModelResult


def _stats_summary(df: pd.DataFrame) -> str:
    """生成基础统计摘要：样本量、评分分布、来源分布。"""
    lines = []
    lines.append(f"总反馈条数: {len(df)}")
    if "user_rating" in df.columns:
        rating = df["user_rating"].dropna()
        if len(rating) > 0:
            lines.append(f"评分均值: {rating.mean():.2f}, 中位数: {rating.median():.1f}")
            lines.append(f"评分分布: 1星 {int((rating < 2).sum())}, 2星 {int(((rating >= 2) & (rating < 3)).sum())}, "
                         f"3星 {int(((rating >= 3) & (rating < 4)).sum())}, 4星 {int(((rating >= 4) & (rating < 5)).sum())}, "
                         f"5星 {int((rating >= 5).sum())}")
    if "source" in df.columns:
        src_counts = df["source"].value_counts()
        lines.append("来源分布: " + ", ".join(f"{k}({v})" for k, v in src_counts.head(10).items()))
    return "\n".join(lines)


def build_agent_context(
    topic_result: TopicModelResult,
    stats_df: Optional[pd.DataFrame] = None,
    extra: Optional[dict[str, Any]] = None,
) -> str:
    """
    把主题建模输出与统计数据拼成一份结构化 Context，供 LLM Agent 生成报告。
    """
    parts = ["## 主题建模结果（用户痛点聚类）\n"]
    parts.append(f"主题数: {topic_result.n_topics}, 参与文档数: {topic_result.n_docs}\n")
    for t in topic_result.topic_infos:
        parts.append(f"- 主题{t.topic_id}: 文档数 {t.doc_count}, 高频词: {', '.join(t.top_words[:10])}")
    parts.append("\n## 业务统计\n")
    if stats_df is not None and len(stats_df) > 0:
        parts.append(_stats_summary(stats_df))
    else:
        parts.append("（无额外统计数据）")
    if extra:
        parts.append("\n## 补充信息\n")
        for k, v in extra.items():
            parts.append(f"- {k}: {v}")
    return "\n".join(parts)
