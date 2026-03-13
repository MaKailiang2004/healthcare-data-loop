# scripts/show_data_head.py
"""在终端打印清洗数据的前 N 条（默认 20）。"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Windows 终端中文显示
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

import pandas as pd
from config.paths import CLEANED_DIR


def main(n: int = 20, path: Path | None = None) -> None:
    path = path or CLEANED_DIR / "user_feedback_cleaned.parquet"
    if not path.exists():
        print(f"文件不存在: {path}")
        return
    df = pd.read_parquet(path)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", None)
    pd.set_option("display.max_colwidth", 60)
    print(df.head(n).to_string())
    print(f"\n共 {len(df)} 条，已显示前 {min(n, len(df))} 条。")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="显示清洗数据前 N 条")
    p.add_argument("-n", type=int, default=20, help="条数，默认 20")
    p.add_argument("--path", type=Path, default=None, help="parquet 路径，默认 cleaned 目录下")
    args = p.parse_args()
    main(n=args.n, path=args.path)
