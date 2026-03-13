# src/cleaning/text_preprocess.py
"""文本预处理：去特殊符号、繁简转换、停用词过滤，可插拔到 Pipeline。"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Optional

import pandas as pd

from src.common.logger import get_etl_logger

logger = get_etl_logger()

# 默认停用词（中英常见无意义词，可按业务扩展）
DEFAULT_STOPWORDS_CN = {
    "的", "了", "是", "在", "我", "有", "和", "就", "不", "人", "都", "一", "一个",
    "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好",
    "自己", "这", "那", "什么", "可以", "能", "与", "及", "等", "之", "或", "及",
}
DEFAULT_STOPWORDS_EN = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "could",
    "should", "may", "might", "must", "shall", "can", "need", "dare",
    "to", "of", "in", "for", "on", "with", "at", "by", "from", "as",
    "into", "through", "during", "before", "after", "above", "below",
}


def _load_stopwords(path: Optional[Path] = None) -> set[str]:
    """从文件或默认集合加载停用词，每行一个词。"""
    if path and path.exists():
        return set(line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    return DEFAULT_STOPWORDS_CN | DEFAULT_STOPWORDS_EN


# 常见繁简映射（部分字符，可替换为 opencc 以覆盖更全）
TRADITIONAL_TO_SIMPLIFIED = {
    "體": "体", "質": "质", "據": "据", "時": "时", "間": "间", "會": "会",
    "個": "个", "們": "们", "這": "这", "樣": "样", "過": "过", "還": "还",
    "說": "说", "請": "请", "謝": "谢", "謝": "谢", "讓": "让", "與": "与",
    "為": "为", "無": "无", "發": "发", "業": "业", "動": "动", "經": "经",
    "對": "对", "開": "开", "關": "关", "問": "问", "題": "题", "見": "见",
    "長": "长", "門": "门", "問": "问", "頭": "头", "點": "点", "電": "电",
    "來": "来", "進": "进", "選": "选", "適": "适", "當": "当", "實": "实",
    "國": "国", "圖": "图", "書": "书", "寫": "写", "讀": "读", "語": "语",
    "論": "论", "調": "调", "資": "资", "訊": "讯", "網": "网", "絡": "络",
    "護": "护", "醫": "医", "療": "疗", "藥": "药", "營": "营", "養": "养",
    "衛": "卫", "術": "术", "術": "术", "複": "复", "雜": "杂", "驗": "验",
    "體": "体", "質": "质", "據": "据", "錄": "录", "顯": "显", "類": "类",
}


def _to_simplified(s: str, mapping: dict[str, str]) -> str:
    return "".join(mapping.get(c, c) for c in s)


def _remove_special(s: str, keep_chars: str = "") -> str:
    """去掉除字母、数字、常见中文、空格及 keep_chars 外的符号。"""
    # 保留中文、英文、数字、空格
    pattern = rf"[^\u4e00-\u9fffA-Za-z0-9\s{re.escape(keep_chars)}]"
    return re.sub(pattern, "", s)


def _remove_stopwords(s: str, stopwords: set[str]) -> str:
    """按空格分词后去停用词（中英文混合时简单按空格与字符类型切）。"""
    if not s.strip():
        return s
    tokens = []
    for part in re.split(r"(\s+)", s):
        if part.isspace():
            tokens.append(part)
            continue
        # 英文按空格已拆；中文按字级过滤停用词（简单实现）
        if part.lower() in stopwords:
            continue
        # 中文：去掉整句中的停用字（逐字）
        if re.search(r"[\u4e00-\u9fff]", part):
            tokens.append("".join(c for c in part if c not in stopwords))
        else:
            tokens.append(part)
    return "".join(tokens).strip()


class TextPreprocessor:
    """
    文本预处理步骤：作用于指定列（默认 feedback_text），
    可选：去特殊符号、繁转简、停用词过滤；结果写回原列或新列。
    """

    def __init__(
        self,
        text_column: str = "feedback_text",
        output_column: str | None = None,
        remove_special: bool = True,
        to_simplified: bool = True,
        simplified_mapping: dict[str, str] | None = None,
        remove_stopwords: bool = True,
        stopwords_path: Optional[Path] = None,
        strip_whitespace: bool = True,
    ) -> None:
        self.text_column = text_column
        self.output_column = output_column or text_column
        self.remove_special = remove_special
        self.to_simplified = to_simplified
        self.simplified_mapping = simplified_mapping or TRADITIONAL_TO_SIMPLIFIED
        self.remove_stopwords = remove_stopwords
        self.stopwords = _load_stopwords(stopwords_path)
        self.strip_whitespace = strip_whitespace

    @property
    def name(self) -> str:
        return "text_preprocessor"

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.text_column not in df.columns:
            logger.warning("文本列 [%s] 不存在，跳过预处理", self.text_column)
            return df
        out = df.copy()
        ser = out[self.text_column].astype(str)
        if self.strip_whitespace:
            ser = ser.str.strip()
        if self.remove_special:
            ser = ser.apply(_remove_special)
        if self.to_simplified:
            ser = ser.apply(lambda x: _to_simplified(x, self.simplified_mapping))
        if self.remove_stopwords:
            ser = ser.apply(lambda x: _remove_stopwords(x, self.stopwords))
        if self.strip_whitespace:
            ser = ser.str.strip()
        out[self.output_column] = ser
        logger.info("文本预处理完成: 列 [%s] -> [%s]", self.text_column, self.output_column)
        return out
