# src/feedback_agent/report_agent.py
"""
分析报告 Agent：接收主题建模与统计 Context，调用 LLM 生成结构化业务分析报告。
支持 OpenAI 接口；无 API Key 时使用本地 Mock 报告，便于一键跑通。
"""

from __future__ import annotations

import os
from typing import Optional

from src.common.logger import get_logger

logger = get_logger("feedback_agent")

# System prompt 从 config 读取，避免硬编码
try:
    from config.prompts import INSIGHT_REPORT_SYSTEM_PROMPT
except ImportError:
    INSIGHT_REPORT_SYSTEM_PROMPT = (
        "你是一名用户反馈分析专家。根据给定的主题与统计数据，用简洁、专业的商业汇报风格输出结构化分析报告，"
        "包含：核心发现、问题摘要、主题洞察、建议措施。直接、客观、无客套话。"
    )


def _call_openai(user_content: str, system_prompt: str, model: str | None = None) -> str:
    """调用 OpenAI Chat Completions，返回助手回复文本。API Key 与模型见 config.api。"""
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("请安装 openai: pip install openai")
    from config.api import OPENAI_BASE_URL, OPENAI_MODEL, get_openai_api_key
    api_key = get_openai_api_key()
    if not api_key:
        raise ValueError("未设置 OPENAI_API_KEY，请在 .env 或环境变量中配置（参考 .env.example）")
    kwargs = {"api_key": api_key}
    if OPENAI_BASE_URL:
        kwargs["base_url"] = OPENAI_BASE_URL
    client = OpenAI(**kwargs)
    model = model or OPENAI_MODEL
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        temperature=0.3,
        max_tokens=2000,
    )
    text = resp.choices[0].message.content or ""
    return text.strip()


def _mock_report(context: str) -> str:
    """无 API 时返回一份基于 Context 的固定结构 Mock 报告，保证流程可跑通。"""
    return f"""# 用户反馈分析报告（Mock）

## 核心发现
- 反馈数据已通过主题建模聚类，识别出多类用户痛点。
- 低分反馈集中与性能、流程和信息可读性相关。
- 各渠道来源分布不均，建议重点优化 app 与 web 端体验。

## 问题摘要
- 主题 0/1/2 等对应的高频词显示存在「加载慢」「失败」「看不懂」等表述，需优先排查接口与文案。
- 评分分布中 3 星及以下占一定比例，需结合主题做归因。

## 主题洞察
- 根据你提供的主题建模结果与高频词，建议为每个主题打上业务标签（如：页面加载慢、预约挂号失败、化验单看不懂），并在看板中做趋势监控。
- 文档数最多的主题代表当前最大声量，应优先做根因分析与改进。

## 建议措施
1. 对高频「慢」「失败」类主题做性能与流程专项排查。
2. 对「看不懂」类主题优化文案与引导。
3. 建立主题—版本—来源的交叉看板，便于定位问题。
4. 将本报告结论同步产品与运营，形成闭环。

---
*本报告为无 API 时的 Mock 示例。配置 OPENAI_API_KEY 后将由 LLM 生成正式报告。*
"""


class ReportAgent:
    """
    接收 Context 文本，调用 LLM（或 Mock）生成结构化分析报告。
    """

    def __init__(
        self,
        system_prompt: Optional[str] = None,
        model: str = "gpt-4o-mini",
        use_mock_if_no_key: bool = True,
    ) -> None:
        self.system_prompt = system_prompt or INSIGHT_REPORT_SYSTEM_PROMPT
        self.model = model
        self.use_mock_if_no_key = use_mock_if_no_key

    def generate(self, context: str) -> str:
        """
        根据 context 生成报告。有 OPENAI_API_KEY 则调 OpenAI，否则按配置返回 Mock。
        """
        if not context or not context.strip():
            logger.warning("Context 为空，返回占位说明")
            return "# 用户反馈分析报告\n\n（未提供主题与统计 Context，无法生成报告。）"
        api_key = os.environ.get("OPENAI_API_KEY")
        if api_key:
            try:
                report = _call_openai(context, self.system_prompt, self.model)
                logger.info("已通过 OpenAI 生成报告")
                return report
            except Exception as e:
                logger.exception("OpenAI 调用失败: %s", e)
                if self.use_mock_if_no_key:
                    logger.info("降级为 Mock 报告")
                    return _mock_report(context)
                raise
        if self.use_mock_if_no_key:
            logger.info("未配置 OPENAI_API_KEY，使用 Mock 报告")
            return _mock_report(context)
        raise ValueError("未配置 OPENAI_API_KEY 且未开启 Mock，无法生成报告")
