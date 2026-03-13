# src/common/logger.py
"""统一日志，便于 ETL 与下游模块复用。"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Optional

# 项目根（healthcare_data_loop）
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
LOGS_DIR = _PROJECT_ROOT / "logs"


def get_logger(
    name: str,
    level: int = logging.INFO,
    log_file: Optional[Path] = None,
) -> logging.Logger:
    """返回已配置的 logger，可选同时落盘。"""
    log = logging.getLogger(name)
    if log.handlers:
        return log
    log.setLevel(level)
    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    h = logging.StreamHandler(sys.stdout)
    h.setFormatter(fmt)
    log.addHandler(h)
    if log_file is not None:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setFormatter(fmt)
        log.addHandler(fh)
    return log


def get_etl_logger(log_file: Optional[Path] = None) -> logging.Logger:
    """ETL 专用 logger，默认写入 logs/etl.log。"""
    if log_file is None:
        log_file = LOGS_DIR / "etl.log"
    return get_logger("etl", log_file=log_file)
