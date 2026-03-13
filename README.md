# 医疗健康数据闭环系统

从数据清洗、用户反馈分析（Agent 驱动）到 BI 看板决策支持的完整数据闭环项目。支持 Mock 数据生成、可组合 ETL 管道、LDA 主题建模、LLM 报告生成与 Streamlit 看板，适用于医疗健康产品的反馈洞察与决策落地。

---

## 一、项目简介

本系统实现「数据 → 洞察 → 决策」的闭环：

1. **数据层**：生成或接入用户反馈数据（含多语言文本），经标准化清洗管道输出高质量数据集。
2. **洞察层**：对清洗后的 `feedback_text` 做 LDA 主题建模，提取用户痛点主题；再通过 LLM Agent 将主题与统计转化为结构化业务分析报告。
3. **决策层**：Streamlit 看板展示核心链路瓶颈（注册转化、版本闪退、功能重复报错）、集成 Agent 报告，并提供「一键转 Jira/PRD」的模拟能力。

整体设计强调**业务导向、模块化、可复用**：清洗步骤可像乐高一样组合，主题与 Agent 可独立复跑，看板与报告路径集中配置。

---

## 二、功能与流程概览

| 环节 | 说明 | 产出 |
|------|------|------|
| Mock 数据 | 生成指定条数（默认 100 万）用户反馈，含 user_id、timestamp、feedback_text、app_version、user_rating、source | `data/raw/user_feedback_raw.parquet` |
| ETL 清洗 | 缺失值/异常值处理、文本预处理（去符号、繁简、停用词）、Pydantic 质量校验 | `data/cleaned/user_feedback_cleaned.parquet` |
| 主题建模 | LDA 对 feedback_text 聚类，得到各主题高频词与文档数 | 供 Agent 的 Context |
| Agent 报告 | 将主题结果 + 业务统计作为 Context，调用 LLM 生成「核心发现 / 问题摘要 / 主题洞察 / 建议措施」报告 | `reports/insight_report.md` |
| BI 看板 | 三处瓶颈可视化（漏斗、折线、柱状）+ 展示 Agent 报告 + 一键转 Jira/PRD 模拟 | 浏览器 http://localhost:8502 |

---

## 三、技术栈

- **语言**：Python 3.x
- **数据处理**：Pandas、PyArrow（Parquet）
- **清洗与校验**：自定义 Pipeline + Pydantic
- **主题建模**：scikit-learn（LDA）、jieba 分词
- **Agent**：OpenAI API（可配置 base_url/model）；无 Key 时降级为 Mock 报告
- **看板**：Streamlit、Plotly 图表

---

## 四、目录结构

```
healthcare_data_loop/
├── config/                 # 配置
│   ├── paths.py            # 数据/报告路径
│   ├── prompts.py          # Agent 用 System Prompt
│   └── api.py              # API Key 与模型等（从环境变量读取）
├── data/
│   ├── raw/                # 原始反馈数据（Mock 或接入）
│   ├── cleaned/            # 清洗后数据
│   └── processed/          # 下游加工结果（可选）
├── src/
│   ├── cleaning/           # 清洗管道：缺失/异常值、文本预处理、质量校验
│   ├── topic_modeling/     # LDA 主题提取
│   ├── feedback_agent/     # Context 构建 + 报告 Agent
│   ├── bi_dashboard/       # Streamlit 看板（图表 + 报告展示）
│   └── common/             # 日志等公共工具
├── scripts/
│   ├── generate_mock_feedback.py   # 生成 Mock 反馈（CSV/Parquet）
│   ├── run_agent_insights.py       # 一键：主题建模 → Agent 报告
│   ├── run_dashboard.py           # 启动看板（终端先打数据前 20 条）
│   └── show_data_head.py           # 终端查看清洗数据前 N 条
├── logs/                   # 运行日志
├── reports/                # Agent 报告等
├── main.py                 # ETL 入口：Mock 生成 + 清洗管道
├── requirements.txt
├── .env.example            # 环境变量示例（复制为 .env 后填写）
└── README.md
```

---

## 五、环境与安装

### 5.1 环境要求

- Python 3.10+
- 建议使用虚拟环境（venv 或 conda）

### 5.2 安装依赖

在项目根目录 `healthcare_data_loop` 下执行：

```bash
pip install -r requirements.txt
```

主要依赖包括：`pandas`、`pyarrow`、`pydantic`、`scikit-learn`、`jieba`、`openai`、`streamlit`、`plotly`。

### 5.3 配置（可选）

- **OpenAI**：若需真实 LLM 报告，将 `.env.example` 复制为 `.env`，填写 `OPENAI_API_KEY=sk-xxx`。未配置时 Agent 自动使用 Mock 报告。
- **路径与模型**：可在 `config/paths.py`、`config/api.py` 中修改数据路径和模型名等。

---

## 六、快速开始

以下命令均在项目根目录 `healthcare_data_loop` 下执行。

### 6.1 生成数据并做 ETL 清洗

```bash
python main.py
```

- 若 `data/raw/user_feedback_raw.parquet` 不存在，会先生成 Mock 数据（默认 100 万条），再执行清洗管道。
- 若已存在 raw 文件，则直接基于现有 raw 做清洗。
- 清洗结果写入 `data/cleaned/user_feedback_cleaned.parquet`。

如需重新生成 100 万条，请先删除 raw 文件再运行 `main.py`。

### 6.2 生成 Agent 洞察报告

```bash
python scripts/run_agent_insights.py
```

- 读取清洗数据 → LDA 主题建模 → 构建 Context → 调用 ReportAgent 生成报告。
- 报告保存至 `reports/insight_report.md`。配置了 `OPENAI_API_KEY` 时使用真实 LLM，否则为 Mock 报告。

### 6.3 启动决策支持看板

```bash
python scripts/run_dashboard.py
```

- 终端会先打印**清洗数据的前 20 条**，再启动 Streamlit。
- 默认在浏览器打开 http://localhost:8502（端口 8502 避免与已有 8501 冲突）。
- 看板内容：三处核心链路瓶颈图表、Agent 报告展示、「一键转化为 Jira/PRD」模拟按钮。

### 6.4 仅查看数据前 N 条（终端）

```bash
python scripts/show_data_head.py -n 20
```

- 默认显示清洗数据前 20 条；`-n 50` 可改为 50 条。
- 使用 `--path` 可指定其他 Parquet 文件（如 raw）。

---

## 七、数据量说明

- **Mock 默认条数**：100 万条（可在 `main.py` 与 `scripts/generate_mock_feedback.py` 中修改 `n_mock` / `n`）。
- **清洗后条数**：会因空文本、异常值等规则略少于原始条数（例如约 99 万条），具体以终端日志为准。
- **看板中的漏斗/闪退/报错数据**：为便于演示，由 `src/bi_dashboard/data_sources.py` 中的模拟数据驱动，与上述 Parquet 条数无关。

---

## 八、模块说明

### 8.1 清洗管道（src/cleaning）

- **Pipeline**：按顺序执行多个 `CleanStep`，支持链式 `add_step()`。
- **MissingValueHandler**：按列删行或填充（固定值/中位数）。
- **OutlierHandler**：按列裁剪数值区间（如 user_rating 限制在 1～5）。
- **TextPreprocessor**：去特殊符号、繁转简、停用词过滤。
- **DataQualityValidator**：必选列与 Pydantic 抽样校验。

可根据需要自由组合、调整顺序或新增步骤。

### 8.2 主题建模（src/topic_modeling）

- **LDAFeedbackExtractor**：对 `feedback_text` 做 jieba 分词 + LDA，输出各主题的 top 词与文档数。
- **TopicModelResult**：包含 `topic_infos`、`doc_topic`、`doc_topic_proba`，供 Agent 与看板使用。

### 8.3 Agent 与报告（src/feedback_agent）

- **build_agent_context**：将主题结果与业务统计拼成 Agent 输入 Context。
- **ReportAgent**：根据 Context 与 `config/prompts.py` 中的 System Prompt 生成结构化报告；支持 OpenAI 与 Mock 降级。

### 8.4 看板（src/bi_dashboard）

- **data_sources.py**：三处瓶颈的模拟数据（注册漏斗、版本闪退率、功能重复报错）。
- **charts.py**：Plotly 漏斗图、折线图、柱状图，瓶颈项红色高亮。
- **app.py**：Streamlit 页面布局、报告展示、Jira/PRD 模拟按钮。

---

## 九、脚本速查

| 脚本 | 作用 |
|------|------|
| `python main.py` | 无 raw 时生成 Mock → 运行清洗管道，写出 cleaned。 |
| `python scripts/generate_mock_feedback.py` | 仅生成 Mock 并写入 raw（可指定条数、格式）。 |
| `python scripts/run_agent_insights.py` | 清洗数据 → 主题建模 → Agent 报告 → 写入 reports/。 |
| `python scripts/run_dashboard.py` | 终端打数据前 20 条 → 启动看板并打开浏览器。 |
| `python scripts/show_data_head.py [-n N]` | 终端查看清洗数据前 N 条。 |

---

## 十、注意事项

- **.env**：请勿将 `.env` 提交到版本库；仅使用 `.env.example` 作为模板，并将真实 Key 写在本地 `.env` 中。
- **端口**：看板默认 8502；若 8501 已被占用，可直接使用当前脚本，或修改 `scripts/run_dashboard.py` 中的 `port`。
- **数据量**：100 万条时 ETL 与主题建模会占用一定时间和内存，可按需将 `n_mock` 调小做本地验证。

如有问题或扩展需求，可优先查看 `config/` 与各 `src` 子模块的注释与文档字符串。

---

## 十一、上传到 GitHub

### 1. 安装 Git

若未安装，请从 [https://git-scm.com/](https://git-scm.com/) 下载安装。

### 2. 在项目根目录初始化并提交

在 `healthcare_data_loop` 目录下打开终端，执行：

```bash
cd D:\Python_Applications\AI_AGENT\healthcare_data_loop

git init
git add .
git status
```

确认列表里**没有** `.env` 和 `data/raw/*.parquet`、`data/cleaned/*.parquet`（已被 `.gitignore` 忽略）。若有 `.env` 被加入，请执行 `git reset HEAD .env` 并从 `.gitignore` 检查是否包含 `.env`。

```bash
git commit -m "初始提交：医疗健康数据闭环（ETL + Agent + 看板）"
```

### 3. 在 GitHub 上新建仓库

1. 登录 [GitHub](https://github.com)，点击右上角 **+** → **New repository**。
2. 填写仓库名（如 `healthcare-data-loop`），选 Public，**不要**勾选 “Add a README”等（本地已有）。
3. 创建后，页面上会显示仓库地址，例如：`https://github.com/你的用户名/healthcare-data-loop.git`。

### 4. 关联远程仓库并推送

将下面命令里的 `你的用户名` 和 `healthcare-data-loop` 换成你的仓库信息：

```bash
git remote add origin https://github.com/你的用户名/healthcare-data-loop.git
git branch -M main
git push -u origin main
```

若使用 SSH：

```bash
git remote add origin git@github.com:你的用户名/healthcare-data-loop.git
git branch -M main
git push -u origin main
```

按提示完成登录或配置 SSH 后即可完成上传。

### 5. 注意事项

- **不要提交 `.env`**：密钥只保留在本地，仓库中已有 `.gitignore` 排除 `.env`。
- **大文件**：`data/raw` 与 `data/cleaned` 下的 `.parquet` 已忽略，他人克隆后需自行运行 `python main.py` 生成数据。
- 若希望仓库包含示例小数据，可单独放一份小体积的示例 Parquet（如 1 万条）并改名为 `user_feedback_sample.parquet`，再在 README 中说明用法。
