# src/cleaning/quality_check.py
"""数据质量校验：基于 Pydantic 的 schema 与业务规则校验，可作 Pipeline 最后一步。"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

import pandas as pd
from pydantic import BaseModel, Field, field_validator

from src.common.logger import get_etl_logger

logger = get_etl_logger()

# 允许的 source 枚举
ALLOWED_SOURCES = {"app", "web", "email", "survey", "客服工单", "unknown"}


class FeedbackRowSchema(BaseModel):
    """单条反馈在清洗后需满足的 schema，用于质量校验。"""

    user_id: str = Field(..., min_length=1)
    timestamp: datetime  # 支持 pd.Timestamp，Pydantic 会做 coercion
    feedback_text: str = Field(..., min_length=1)
    app_version: str = Field(..., min_length=1)
    user_rating: Optional[float] = Field(None, ge=1.0, le=5.0)
    source: str = Field(..., min_length=1)

    @field_validator("timestamp", mode="before")
    @classmethod
    def coerce_timestamp(cls, v: Any) -> datetime:
        if isinstance(v, pd.Timestamp):
            return v.to_pydatetime()
        return v

    @field_validator("source")
    @classmethod
    def source_allowed(cls, v: str) -> str:
        if v not in ALLOWED_SOURCES:
            raise ValueError(f"source 必须在 {ALLOWED_SOURCES} 内")
        return v

    @field_validator("user_rating", mode="before")
    @classmethod
    def rating_null_or_numeric(cls, v: Any) -> Optional[float]:
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return None
        try:
            x = float(v)
            return x if 1 <= x <= 5 else None
        except (TypeError, ValueError):
            return None


class DataQualityValidator:
    """
    质量校验步骤：校验列存在性、非空行数、可选抽样 Pydantic 校验。
    不修改数据，仅校验；失败时抛异常或记日志由调用方决定。
    """

    def __init__(
        self,
        required_columns: list[str] | None = None,
        schema_class: type[BaseModel] = FeedbackRowSchema,
        sample_validate_ratio: float = 0.0,
        raise_on_failure: bool = True,
    ) -> None:
        self.required_columns = required_columns or [
            "user_id", "timestamp", "feedback_text", "app_version", "user_rating", "source"
        ]
        self.schema_class = schema_class
        self.sample_validate_ratio = sample_validate_ratio  # 0 表示不做行级抽样
        self.raise_on_failure = raise_on_failure

    @property
    def name(self) -> str:
        return "data_quality_validator"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        # 1) 必选列存在
        missing = [c for c in self.required_columns if c not in df.columns]
        if missing:
            msg = f"缺少必选列: {missing}"
            if self.raise_on_failure:
                raise ValueError(msg)
            logger.error(msg)
            return df

        # 2) 关键列非空数量
        for col in ["user_id", "feedback_text", "source"]:
            if col not in df.columns:
                continue
            non_null = df[col].notna().sum()
            empty_str = (df[col].astype(str).str.strip() == "").sum()
            invalid = len(df) - non_null + empty_str
            if invalid > 0:
                logger.warning("列 [%s] 存在 %d 条空/无效", col, invalid)
        if "user_rating" in df.columns:
            in_range = df["user_rating"].between(1, 5).sum()
            logger.info("user_rating 在 [1,5] 内条数: %d / %d", in_range, len(df))

        # 3) 可选：抽样 Pydantic 校验
        if self.schema_class and self.sample_validate_ratio > 0 and len(df) > 0:
            n = max(1, int(len(df) * self.sample_validate_ratio))
            sample = df.sample(n=n, random_state=42)
            errors = 0
            for _, row in sample.iterrows():
                try:
                    self.schema_class.model_validate(row.to_dict())
                except Exception:
                    errors += 1
            if errors > 0:
                msg = f"抽样校验失败: {errors}/{n} 条不符合 schema"
                if self.raise_on_failure:
                    raise ValueError(msg)
                logger.warning(msg)
            else:
                logger.info("抽样校验通过: %d 条", n)

        logger.info("数据质量校验通过")
        return df
