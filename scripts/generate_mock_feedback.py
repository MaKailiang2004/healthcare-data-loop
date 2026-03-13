# scripts/generate_mock_feedback.py
"""
生成医疗健康产品用户反馈 Mock 数据，用于 ETL 与看板联调。
输出字段：user_id, timestamp, feedback_text, app_version, user_rating, source
支持多语言、长短不一的文本，可写 CSV 或 Parquet。
"""

from __future__ import annotations

import random
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal

import pandas as pd

# 可选：从项目根解析，便于直接运行脚本
_SCRIPT_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _SCRIPT_DIR.parent
RAW_DIR = _PROJECT_ROOT / "data" / "raw"

# 反馈来源
SOURCES = ["app", "web", "email", "survey", "客服工单"]

# 版本号样式
APP_VERSIONS = ["1.0.0", "1.1.0", "1.2.3", "2.0.0", "2.0.1", "2.1.0", "3.0.0"]

# 多语言、长短不一的反馈模板（简体、繁体、英文，含短句与长句）
FEEDBACK_TEMPLATES = [
    # 简体短
    "血压记录很准，推荐。",
    "步数经常对不上，希望修复。",
    "睡眠分析有用，继续优化。",
    # 简体长
    "用了半年了，整体体验不错，就是偶尔同步会慢，希望下一版能改进一下同步逻辑，谢谢。",
    "健康报告里的图表很清晰，但建议增加导出 PDF 功能，方便发给医生看。",
    "心率监测在运动时有时候会断，不知道是不是手环接触问题，客服说会反馈给产品。",
    # 繁体
    "體重記錄很方便，但希望能支援多個單位切換。",
    "用了一個月，整體滿意，建議增加飲食記錄。",
    "睡眠品質分析很詳細，推薦給家人用了。",
    # English short
    "Good app, easy to use.",
    "Crash when opening reports, please fix.",
    "Heart rate monitor is accurate.",
    # English long
    "I have been using this for 3 months. The step counter is great but the calorie estimate seems off. Would be nice to have a manual adjustment.",
    "Blood pressure tracking is exactly what I needed. Sync with my doctor's portal would be a plus.",
    "Sleep tracking works well. Sometimes the app is slow to load in the morning. Otherwise satisfied.",
]

# 少量带噪声的句子（含特殊符号、多余空格，用于测试清洗）
NOISY_SUFFIXES = [
    "",
    "  ",
    " @#$ ",
    "谢谢！！",
    "。。。",
    "!!!",
    "  请尽快处理  ",
]


def _random_ts(
    start: datetime | None = None,
    end: datetime | None = None,
) -> datetime:
    if start is None:
        start = datetime.now() - timedelta(days=365)
    if end is None:
        end = datetime.now()
    delta = (end - start).total_seconds()
    return start + timedelta(seconds=random.uniform(0, delta))


def _pick_feedback() -> str:
    base = random.choice(FEEDBACK_TEMPLATES)
    if random.random() < 0.15:
        base = base + random.choice(NOISY_SUFFIXES)
    return base.strip() or base


def generate_mock_feedback(
    n: int = 1_000_000,
    seed: int | None = 42,
    rating_missing_ratio: float = 0.05,
    text_missing_ratio: float = 0.01,
) -> pd.DataFrame:
    """
    生成 n 条用户反馈 Mock 数据。
    rating_missing_ratio / text_missing_ratio 控制缺失比例，便于测试清洗逻辑。
    """
    if seed is not None:
        random.seed(seed)
    rows = []
    for _ in range(n):
        user_id = str(uuid.uuid4())
        timestamp = _random_ts()
        feedback_text = _pick_feedback()
        if random.random() < text_missing_ratio:
            feedback_text = ""  # 缺失或空
        app_version = random.choice(APP_VERSIONS)
        if random.random() < rating_missing_ratio:
            user_rating = None
        else:
            # 少量异常值：0 或 6，用于测试异常值处理
            r = random.random()
            if r < 0.02:
                user_rating = 0
            elif r < 0.04:
                user_rating = 6
            else:
                user_rating = random.randint(1, 5)
        source = random.choice(SOURCES)
        rows.append({
            "user_id": user_id,
            "timestamp": timestamp,
            "feedback_text": feedback_text,
            "app_version": app_version,
            "user_rating": user_rating,
            "source": source,
        })
    return pd.DataFrame(rows)


def save_feedback(
    df: pd.DataFrame,
    out_path: Path | str,
    format: Literal["csv", "parquet"] = "parquet",
) -> Path:
    """写入 CSV 或 Parquet，自动创建目录。"""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if format == "parquet":
        df.to_parquet(out_path, index=False)
    else:
        df.to_csv(out_path, index=False, encoding="utf-8-sig")
    return out_path


def main(
    n: int = 1_000_000,
    output_dir: Path | str | None = None,
    format: Literal["csv", "parquet"] = "parquet",
    seed: int | None = 42,
) -> pd.DataFrame:
    """生成 Mock 数据并保存，返回 DataFrame。"""
    output_dir = Path(output_dir or RAW_DIR)
    filename = "user_feedback_raw." + ("csv" if format == "csv" else "parquet")
    out_path = output_dir / filename
    df = generate_mock_feedback(n=n, seed=seed)
    save_feedback(df, out_path, format=format)
    print(f"已生成 {len(df)} 条 Mock 反馈，已保存: {out_path}")
    return df


if __name__ == "__main__":
    main(n=1_000_000, format="parquet")
