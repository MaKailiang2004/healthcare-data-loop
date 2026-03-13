# scripts/run_dashboard.py
"""启动决策支持看板（需在项目根目录执行）。先在终端打印数据前 20 条，再启动看板并打开浏览器。"""

from __future__ import annotations

import subprocess
import sys
import time
import webbrowser
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

if __name__ == "__main__":
    # Windows 终端中文
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    # 在终端显示清洗数据前 20 条
    cleaned_path = PROJECT_ROOT / "data" / "cleaned" / "user_feedback_cleaned.parquet"
    if cleaned_path.exists():
        import pandas as pd
        pd.set_option("display.max_columns", None)
        pd.set_option("display.width", None)
        pd.set_option("display.max_colwidth", 60)
        df = pd.read_parquet(cleaned_path)
        n_show = 20
        print("======== 清洗数据前 20 条 ========")
        print(df.head(n_show).to_string())
        print(f"\n共 {len(df)} 条，已显示前 {n_show} 条。\n")
    else:
        print(f"未找到清洗数据: {cleaned_path}，跳过预览。\n")

    app_path = PROJECT_ROOT / "src" / "bi_dashboard" / "app.py"
    port = 8502
    url = f"http://localhost:{port}"
    # 启动 Streamlit，再自动打开浏览器
    proc = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", str(app_path), f"--server.port={port}"],
        cwd=str(PROJECT_ROOT),
    )
    time.sleep(2.5)
    webbrowser.open(url)
    print(f"已在浏览器打开: {url} （若未打开请手动访问）")
    proc.wait()
