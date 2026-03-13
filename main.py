# main.py
"""
ETL 调用示例：生成 Mock 数据 → 运行清洗管道 → 质量校验 → 写出清洗结果。
展示各组件如何像乐高一样自由组合。
"""

from __future__ import annotations

import sys
from pathlib import Path

# 保证以项目根为工作目录，便于导入 src
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from config.paths import CLEANED_DIR, RAW_DIR
from scripts.generate_mock_feedback import generate_mock_feedback, save_feedback
from src.cleaning import (
    DataQualityValidator,
    MissingValueHandler,
    OutlierHandler,
    Pipeline,
    TextPreprocessor,
)


def build_feedback_cleaning_pipeline() -> Pipeline:
    """组装反馈数据清洗管道：缺失 → 异常值 → 文本预处理 → 质量校验。"""
    return (
        Pipeline([], name="feedback_cleaning")
        .add_step(
            MissingValueHandler(
                drop_rows_for_columns=["feedback_text"],
                fill_value_map={"source": "unknown", "app_version": "unknown"},
                fill_median_columns=["user_rating"],
            )
        )
        .add_step(
            OutlierHandler(
                clip_rules={"user_rating": (1.0, 5.0)},
            )
        )
        .add_step(
            TextPreprocessor(
                text_column="feedback_text",
                remove_special=True,
                to_simplified=True,
                remove_stopwords=True,
            )
        )
        .add_step(
            DataQualityValidator(
                sample_validate_ratio=0.001,
                raise_on_failure=True,
            )
        )
    )


def main(
    n_mock: int = 1_000_000,
    raw_path: Path | None = None,
    cleaned_path: Path | None = None,
    seed: int = 42,
) -> None:
    raw_path = raw_path or RAW_DIR / "user_feedback_raw.parquet"
    cleaned_path = cleaned_path or CLEANED_DIR / "user_feedback_cleaned.parquet"

    # 1) 若无原始数据则生成 Mock
    if not raw_path.exists():
        print("未发现原始数据，正在生成 Mock 反馈...")
        df_raw = generate_mock_feedback(n=n_mock, seed=seed)
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        save_feedback(df_raw, raw_path, format="parquet")
        print(f"Mock 数据已写入: {raw_path}")
    else:
        print(f"使用已有原始数据: {raw_path}")
        df_raw = pd.read_parquet(raw_path)

    # 2) 运行清洗管道
    pipeline = build_feedback_cleaning_pipeline()
    df_cleaned = pipeline.transform(df_raw)

    # 3) 写出清洗结果
    CLEANED_DIR.mkdir(parents=True, exist_ok=True)
    df_cleaned.to_parquet(cleaned_path, index=False)
    print(f"清洗完成，行数: {len(df_raw)} -> {len(df_cleaned)}，已写入: {cleaned_path}")


if __name__ == "__main__":
    main()
