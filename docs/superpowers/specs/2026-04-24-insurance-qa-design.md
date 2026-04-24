# 保险条款销售话术生成框架 — 设计文档

## 1. 概述

本框架用于自动读取保险条款 PDF，利用大语言模型（DeepSeek / Kimi）将其转化为销售/展业话术问答对，输出为 CSV 文件，供业务员培训或智能客服使用。

## 2. 目标

- 支持批量处理多个 PDF 保险条款文件
- 自动识别险种类型，针对不同险种采用差异化提问策略
- 生成包含 `question`、`expect_answer`、`source_text` 三列的 CSV
- 销售话术风格：业务员向客户讲解条款时的标准应答
- 所有调试和运行必须在 Python 虚拟环境中进行

## 3. 架构设计

```
insurance-qa-framework/
├── venv/                        # Python 虚拟环境（必须）
├── config.yaml                  # API Key、模型参数、生成配置
├── main.py                      # 入口脚本（支持单文件/批量文件夹）
├── pdf_parser.py                # PDF 文本提取（文字版）
├── policy_classifier.py         # 识别险种类型
├── chapter_splitter.py          # 按章节拆分条款
├── prompt_manager.py            # 加载对应提问策略
├── prompts/                     # 各险种提问模板目录
│   ├── base.json                # 通用维度（犹豫期、免责条款等）
│   ├── annuity.json             # 年金险专用
│   ├── critical_illness.json    # 重疾险专用
│   ├── health.json              # 健康险专用
│   ├── medical.json             # 医疗险专用
│   └── life.json                # 寿险专用
├── qa_generator.py              # 调用 DeepSeek / Kimi API
├── csv_exporter.py              # 导出 CSV
├── requirements.txt
└── logs/                        # 运行日志
    └── error.log
```

## 4. 模块职责

### 4.1 pdf_parser.py
- 输入：PDF 文件路径
- 输出：完整文本字符串
- 使用 PyMuPDF (fitz) 提取文字版 PDF 的文本内容
- 后续可扩展 OCR 支持扫描件

### 4.2 policy_classifier.py
- 输入：PDF 文本内容 + 文件名
- 输出：险种类型标签（`annuity`, `critical_illness`, `health`, `medical`, `life` 等）
- 策略：优先从文本内容匹配关键词，fallback 到文件名识别

### 4.3 chapter_splitter.py
- 输入：完整文本
- 输出：章节列表，每个元素为 `(chapter_title, chapter_content)`
- 基于正则匹配标准化章节标题，如"第一条"、"第二章"、"第 X 节"等

### 4.4 prompt_manager.py
- 输入：险种类型
- 输出：该险种对应的提问模板（JSON 格式）
- 模板覆盖 20~30 个提问维度，按场景分类

### 4.5 qa_generator.py
- 输入：章节内容 + 提问模板 + API 配置
- 输出：问答对列表 `[{"question": "...", "expect_answer": "...", "source_text": "..."}]`
- 调用 DeepSeek / Kimi API（OpenAI 兼容格式）
- 支持重试机制和限速控制

### 4.6 csv_exporter.py
- 输入：问答对列表 + 输出配置
- 输出：CSV 文件
- 支持分散模式（每个 PDF 一个 CSV）和合并模式（汇总到一个 CSV）

## 5. 数据流

```
输入（文件/文件夹）
    │
    ▼
遍历所有 PDF
    │
    ├──► pdf_parser → 提取全文
    │         │
    │         ▼
    ├──► policy_classifier → 识别险种
    │         │
    │         ▼
    ├──► chapter_splitter → 拆分为章节
    │         │
    │         ▼
    ├──► prompt_manager → 加载险种提问模板
    │         │
    │         ▼
    ├──► qa_generator → 逐章生成问答（调 API）
    │         │
    │         ▼
    └──► csv_exporter → 输出 CSV
```

## 6. 险种识别与差异化提问策略

### 6.1 识别规则

| 险种 | 文本/文件名关键词 |
|------|------------------|
| 年金险 | 年金、养老、生存金、祝寿金 |
| 重疾险 | 重疾、重大疾病、轻症、中症 |
| 医疗险 | 医疗、住院、门诊、报销、百万医疗 |
| 寿险 | 寿险、身故、定期寿、终身寿 |
| 健康险 | 健康、护理、失能 |

### 6.2 提问模板维度（每个险种 20~30 个）

以 **年金险** 为例：

**利益类：**
- 什么时候开始领取年金？
- 领取方式有哪些（年领/月领）？
- 保证领取期是多久？
- 分红是怎么计算的？
- 身故时给付多少？

**规则类：**
- 犹豫期是多少天？
- 宽限期是多少天？
- 免责条款有哪些？
- 保单贷款额度是多少？

**操作类：**
- 怎么申请领取年金？
- 受益人可以变更吗？
- 退保能拿多少钱？

**异议处理类：**
- 客户说"时间太长，不如存银行"怎么回应？
- 客户说"分红不确定，不划算"怎么回应？

## 7. 批量处理设计

### 7.1 输入模式
- `main.py --input path/to/file.pdf` — 处理单个文件
- `main.py --input path/to/folder/` — 遍历文件夹下所有 `.pdf`

### 7.2 输出模式（config.yaml 配置）
- `output_mode: separate` — 每个 PDF 输出同名 CSV
- `output_mode: merged` — 所有结果合并到一个 CSV，增加 `source_file` 列

### 7.3 进度显示
终端输出实时进度：`[3/15] 正在处理：友邦年金险.pdf — 第 5/12 章`

## 8. 错误处理与日志

| 场景 | 处理方式 |
|------|---------|
| PDF 解析失败 | 记录 `logs/error.log`，跳过该文件，继续处理其他 |
| API 调用失败 | 自动重试 3 次（指数退避），仍失败则记录并跳过该章节 |
| API 限流 | 支持配置 `qps_limit`，请求间隔控制 |
| 险种识别失败 | fallback 到 `base.json` 通用模板 |

## 9. 技术栈

- **Python 3.10+**
- **PDF 解析：** PyMuPDF (fitz)
- **API 调用：** `openai` SDK（兼容 DeepSeek / Kimi 的 OpenAI 兼容模式）
- **配置管理：** PyYAML
- **CSV 处理：** 标准库 `csv`

## 10. 配置说明（config.yaml）

```yaml
api:
  base_url: "https://api.deepseek.com/v1"  # 或 Kimi 的地址
  model: "deepseek-chat"                    # 或 kimi 的模型名
  api_key: ""                               # 从环境变量读取，此处留空
  max_retries: 3
  qps_limit: 2

generation:
  output_mode: separate   # separate | merged
  output_dir: ./output/
  questions_per_chapter: 5  # 每章生成问答对数量

logging:
  level: INFO
  file: logs/error.log
```

**API Key 管理：** 通过环境变量 `DEEPSEEK_API_KEY` 或 `KIMI_API_KEY` 传入，禁止硬编码到代码或配置文件中提交到版本控制。

## 11. 使用方式

```bash
# 1. 创建虚拟环境（必须）
python3 -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 设置 API Key
export DEEPSEEK_API_KEY="your-api-key"

# 4. 运行
python main.py --input ./pdfs/
```

## 12. 安全与约束

- **必须在虚拟环境中运行**：所有调试、安装依赖、执行脚本都在 `venv` 中进行
- **API Key 安全**：通过环境变量注入，不提交到 Git
- **数据隐私**：PDF 内容通过 API 传输，确保使用合规的 API 服务

## 13. 扩展预留

- OCR 支持：后续在 `pdf_parser.py` 中增加扫描件识别（如 paddleocr / easyocr）
- Web 界面：可基于 Streamlit 封装可视化操作界面
- 人工审核：增加中间层，先生成草稿 CSV，人工确认后再定稿
