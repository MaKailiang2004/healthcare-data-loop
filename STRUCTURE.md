# 医疗健康数据闭环 — 核心目录结构

```
healthcare_data_loop/
├── config/                     # 配置：环境变量、数据源、模型/API 等
├── data/
│   ├── raw/                    # 原始数据（接入后未清洗）
│   ├── cleaned/                # 清洗后数据
│   └── processed/              # 下游可用的加工结果（特征、主题等）
├── src/
│   ├── ingestion/              # 数据接入：多源拉取、格式统一
│   ├── cleaning/               # 数据清洗：Pandas/PySpark 管道
│   ├── feedback_agent/         # 用户反馈分析：LangChain/LLM Agent
│   ├── topic_modeling/         # 主题建模：BERTopic / LDA
│   ├── bi_dashboard/           # BI 看板：Streamlit 应用
│   └── common/                 # 公共：日志、配置加载、异常、类型定义
├── tests/
│   ├── unit/                   # 单元测试
│   └── integration/            # 集成/管道测试
├── logs/                       # 运行时日志输出
├── docs/                       # 业务与设计文档
└── reports/                    # 测试报告、分析报告等产出
```

## 模块职责简述

| 目录 | 职责 |
|------|------|
| **config** | 集中管理配置，支持多环境，避免硬编码。 |
| **data/** | 按数据生命周期划分：原始 → 清洗 → 加工，便于溯源与重跑。 |
| **ingestion** | 对接业务数据源，输出统一 schema 至 raw。 |
| **cleaning** | 去重、缺失与异常值处理、标准化，输出至 cleaned。 |
| **feedback_agent** | 基于 LLM 的反馈理解、分类与摘要，驱动业务改进。 |
| **topic_modeling** | 对反馈/文本做主题发现与标签，供看板与决策使用。 |
| **bi_dashboard** | Streamlit 看板：指标、主题分布、趋势与下钻。 |
| **common** | 日志、配置读取、自定义异常与共享类型，保证可观测与健壮性。 |
| **tests** | 单元测试保证单模块正确性，集成测试保证管道端到端。 |
| **logs / docs / reports** | 运维与交付产物，便于审计与复盘。 |

以上结构满足：业务导向、OOP/模块化、类型提示与日志规范，便于后续按模块落地实现。
