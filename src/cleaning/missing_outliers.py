# src/cleaning/missing_outliers.py
"""缺失值与异常值处理：可单独使用或接入 Pipeline。"""

from __future__ import annotations

from typing import Any

import pandas as pd

from src.common.logger import get_etl_logger

logger = get_etl_logger()


class MissingValueHandler:
    """
    缺失值处理：按列策略填充或删行。
    策略示例：feedback_text 空则删行，user_rating 用中位数填充，分类列用 'unknown'。
    """

    def __init__(
        self,
        drop_rows_for_columns: list[str] | None = None,
        fill_value_map: dict[str, Any] | None = None,
        fill_median_columns: list[str] | None = None,
    ) -> None:
        self.drop_rows_for_columns = drop_rows_for_columns or []
        self.fill_value_map = fill_value_map or {}
        self.fill_median_columns = fill_median_columns or []

    @property
    def name(self) -> str:
        return "missing_value_handler"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()
        for col in self.drop_rows_for_columns:
            if col not in out.columns:
                continue
            before = len(out)
            out = out.dropna(subset=[col])
            # 文本列：空字符串视为缺失
            if out[col].dtype == object:
                out = out[out[col].astype(str).str.strip() != ""]
            after = len(out)
            if before != after:
                logger.info("列 [%s] 缺失/空值删行: %d -> %d", col, before, after)
        for col, val in self.fill_value_map.items():
            if col not in out.columns:
                continue
            out[col] = out[col].fillna(val)
            logger.debug("列 [%s] 已用 %s 填充缺失", col, val)
        for col in self.fill_median_columns:
            if col not in out.columns:
                continue
            median_val = out[col].median()
            out[col] = out[col].fillna(median_val)
            logger.info("列 [%s] 缺失已用中位数 %s 填充", col, median_val)
        return out


class OutlierHandler:
    """
    异常值处理：对数值列按区间裁剪（如 user_rating 限制在 1~5）。
    """

    def __init__(
        self,
        clip_rules: dict[str, tuple[float | int, float | int]] | None = None,
    ) -> None:
        # 列名 -> (min, max)
        self.clip_rules = clip_rules or {}

    @property
    def name(self) -> str:
        return "outlier_handler"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        out = df.copy()
        for col, (lo, hi) in self.clip_rules.items():
            if col not in out.columns:
                continue
            before_bad = ((out[col] < lo) | (out[col] > hi)).sum()
            out[col] = out[col].clip(lower=lo, upper=hi)
            if before_bad > 0:
                logger.info("列 [%s] 异常值裁剪 [%s, %s]，影响 %d 条", col, lo, hi, before_bad)
        return out
