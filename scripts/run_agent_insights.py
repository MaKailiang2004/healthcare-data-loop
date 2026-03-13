# scripts/run_agent_insights.py
"""
一键执行「Agent 驱动洞察」：清洗数据 → 主题建模 → 构建 Context → LLM 报告 → 落盘。
将「耗时数日」的手工分析压缩为分钟级产出。
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from config.paths import CLEANED_DIR, REPORTS_DIR
from src.feedback_agent import ReportAgent, build_agent_context
from src.topic_modeling import extract_pain_point_themes


def run(
    cleaned_path: Path | None = None,
    report_path: Path | None = None,
    n_topics: int = 8,
    n_top_words: int = 10,
) -> str:
    """
    从清洗后的 Parquet 读入 → LDA 主题建模 → 拼 Context → Agent 生成报告 → 写入 reports/。
    返回报告正文。
    """
    cleaned_path = cleaned_path or CLEANED_DIR / "user_feedback_cleaned.parquet"
    report_path = report_path or REPORTS_DIR / "insight_report.md"

    if not cleaned_path.exists():
        raise FileNotFoundError(f"未找到清洗数据: {cleaned_path}，请先执行 main.py 完成 ETL。")

    df = pd.read_parquet(cleaned_path)
    if "feedback_text" not in df.columns:
        raise ValueError("清洗数据中缺少 feedback_text 列")

    # 主题建模
    topic_result = extract_pain_point_themes(
        df,
        n_topics=n_topics,
        n_top_words=n_top_words,
    )
    # Context
    context = build_agent_context(topic_result, stats_df=df)
    # Agent 报告
    agent = ReportAgent(use_mock_if_no_key=True)
    report = agent.generate(context)

    # 落盘
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report, encoding="utf-8")
    print(f"报告已写入: {report_path}")
    return report


if __name__ == "__main__":
    run()
