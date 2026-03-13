# config/paths.py
"""数据与产出路径集中配置，避免硬编码。"""

from pathlib import Path

# 项目根目录
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
CLEANED_DIR = DATA_DIR / "cleaned"
PROCESSED_DIR = DATA_DIR / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

# 默认 Mock 与清洗产出文件名
DEFAULT_RAW_FEEDBACK_FILE = "user_feedback_raw.parquet"
DEFAULT_CLEANED_FEEDBACK_FILE = "user_feedback_cleaned.parquet"
