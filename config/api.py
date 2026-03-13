# config/api.py
"""API 相关配置：密钥从环境变量读取，其它参数可在此集中维护。"""

from __future__ import annotations

import os
from typing import Optional

# 可选：在项目入口加载 .env，使本地开发时无需手动 export
def _load_dotenv() -> None:
    try:
        from dotenv import load_dotenv
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        load_dotenv(root / ".env")
    except ImportError:
        pass

_load_dotenv()


# ----- 密钥（仅从环境变量读，不要写进代码） -----
def get_openai_api_key() -> Optional[str]:
    """OpenAI API Key，来源：环境变量 OPENAI_API_KEY 或 .env。"""
    return os.environ.get("OPENAI_API_KEY")


def get_jira_api_token() -> Optional[str]:
    """Jira API Token（若后续对接 Jira），来源：环境变量 JIRA_API_TOKEN 或 .env。"""
    return os.environ.get("JIRA_API_TOKEN")


# ----- 可写在此处的非敏感配置 -----
OPENAI_BASE_URL: Optional[str] = os.environ.get("OPENAI_BASE_URL")  # 兼容代理或自建
OPENAI_MODEL: str = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_MAX_TOKENS: int = 2000
OPENAI_TEMPERATURE: float = 0.3
