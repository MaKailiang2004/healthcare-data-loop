# src/topic_modeling/lda_extractor.py
"""
基于 LDA 的用户反馈主题提取：从 feedback_text 中聚类出「用户痛点主题」，
输出每主题的高频词、文档归属及统计，供下游 Agent 使用。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import jieba
import pandas as pd
from sklearn.decomposition import LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer

from src.common.logger import get_logger

logger = get_logger("topic_modeling")


@dataclass
class TopicInfo:
    """单个主题的信息：ID、高频词、文档数、建议标签（可选）。"""
    topic_id: int
    top_words: list[str]
    doc_count: int
    label: str = ""


@dataclass
class TopicModelResult:
    """主题建模完整结果，供 Agent 与看板消费。"""
    topic_infos: list[TopicInfo] = field(default_factory=list)
    doc_topic: Optional[pd.Series] = None  # 每行对应文档的主主题 ID
    doc_topic_proba: Optional[pd.DataFrame] = None  # 每文档的主题分布
    n_topics: int = 0
    n_docs: int = 0


def _segment_cn(text: str) -> str:
    """简单中文分词并用空格拼接，供 CountVectorizer 使用。"""
    if not isinstance(text, str) or not text.strip():
        return ""
    return " ".join(jieba.lcut(text.strip()))


class LDAFeedbackExtractor:
    """
    对 feedback_text 做 LDA 聚类，提取用户痛点主题。
    支持配置主题数、每主题词数、分词与向量化参数，便于复用与调参。
    """

    def __init__(
        self,
        n_topics: int = 8,
        n_top_words: int = 10,
        max_df: float = 0.95,
        min_df: int = 2,
        max_features: int = 5000,
        lda_max_iter: int = 20,
        random_state: int = 42,
        text_column: str = "feedback_text",
    ) -> None:
        self.n_topics = n_topics
        self.n_top_words = n_top_words
        self.max_df = max_df
        self.min_df = min_df
        self.max_features = max_features
        self.lda_max_iter = lda_max_iter
        self.random_state = random_state
        self.text_column = text_column
        self._vectorizer: Optional[CountVectorizer] = None
        self._lda: Optional[LatentDirichletAllocation] = None

    def fit_transform(self, df: pd.DataFrame) -> TopicModelResult:
        """
        在 df 上拟合 LDA 并返回主题结果与每文档主题归属。
        """
        if self.text_column not in df.columns:
            raise ValueError(f"缺少文本列: {self.text_column}")
        texts = df[self.text_column].fillna("").astype(str)
        # 分词
        segmented = texts.apply(_segment_cn)
        # 过滤空文档
        non_empty = segmented.str.len() > 0
        if non_empty.sum() == 0:
            raise ValueError("无有效文本可进行主题建模")
        X_texts = segmented[non_empty]

        self._vectorizer = CountVectorizer(
            max_df=self.max_df,
            min_df=self.min_df,
            max_features=self.max_features,
            token_pattern=r"(?u)\b\w+\b",
        )
        X = self._vectorizer.fit_transform(X_texts)
        feature_names = self._vectorizer.get_feature_names_out().tolist()

        self._lda = LatentDirichletAllocation(
            n_components=self.n_topics,
            max_iter=self.lda_max_iter,
            random_state=self.random_state,
        )
        doc_topic_proba = self._lda.fit_transform(X)  # (n_docs, n_topics)
        topic_infos = []
        for k in range(self.n_topics):
            top_indices = self._lda.components_[k].argsort()[-self.n_top_words:][::-1]
            top_words = [feature_names[i] for i in top_indices if i < len(feature_names)]
            doc_count = int((doc_topic_proba.argmax(axis=1) == k).sum())
            topic_infos.append(
                TopicInfo(topic_id=k, top_words=top_words, doc_count=doc_count)
            )
        # 对齐回原 df 行：未参与拟合的行主题为 -1
        doc_topic = pd.Series(-1, index=df.index, dtype=int)
        doc_topic_proba_full = pd.DataFrame(
            index=df.index,
            columns=[f"topic_{i}" for i in range(self.n_topics)],
            dtype=float,
        )
        doc_topic.loc[non_empty] = doc_topic_proba.argmax(axis=1).astype(int)
        doc_topic_proba_full.loc[non_empty] = doc_topic_proba
        logger.info(
            "LDA 拟合完成: %d 主题, 有效文档 %d",
            self.n_topics,
            int(non_empty.sum()),
        )
        return TopicModelResult(
            topic_infos=topic_infos,
            doc_topic=doc_topic,
            doc_topic_proba=doc_topic_proba_full,
            n_topics=self.n_topics,
            n_docs=int(non_empty.sum()),
        )


def extract_pain_point_themes(df: pd.DataFrame, **kwargs) -> TopicModelResult:
    """
    便捷函数：对包含 feedback_text 的 DataFrame 做 LDA，返回 TopicModelResult。
    kwargs 透传给 LDAFeedbackExtractor 构造。
    """
    extractor = LDAFeedbackExtractor(**kwargs)
    return extractor.fit_transform(df)
