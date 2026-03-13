# src/cleaning/base.py
"""
清洗管道基类与步骤协议：所有步骤可像乐高一样自由组合、复用。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

import pandas as pd

from src.common.logger import get_etl_logger

logger = get_etl_logger()


@runtime_checkable
class CleanStep(Protocol):
    """单步清洗逻辑协议：接收 DataFrame，返回新 DataFrame，不强制修改原表。"""

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        ...
    
    @property
    def name(self) -> str:
        ...


class Pipeline:
    """
    标准化清洗管道：按顺序执行多个 CleanStep，便于组合与复用。
    """

    def __init__(self, steps: list[CleanStep], name: str = "cleaning_pipeline") -> None:
        self.steps = list(steps)
        self._name = name

    def add_step(self, step: CleanStep) -> Pipeline:
        """链式追加步骤，便于灵活组装。"""
        self.steps.append(step)
        return self

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """依次执行各步骤，并打日志。"""
        out = df
        for step in self.steps:
            n_before = len(out)
            out = step.transform(out)
            n_after = len(out)
            logger.info(
                "步骤 [%s] 完成: 行数 %d -> %d",
                getattr(step, "name", step.__class__.__name__),
                n_before,
                n_after,
            )
        return out

    def __call__(self, df: pd.DataFrame) -> pd.DataFrame:
        return self.transform(df)
