# InsureQGen

保险条款智能问答生成工具。读取 PDF 格式的保险条款，利用大模型自动生成内部查询用的问答对（Q&A），输出为 CSV 文件。

## 功能特性

- 支持批量处理多个 PDF 文件
- 自动识别保险类型（年金险、重疾险、医疗险、寿险、健康险）
- 智能章节切分，支持多种章节格式：
  - `第X章` / `第X条`（传统格式）
  - `一、` / `二、`（中文数字顿号格式）
  - `1 ` / `2 `（阿拉伯数字格式）
  - `1.1` / `8.5.3`（层级编号格式）
- 多厂商 API 支持（DeepSeek、Kimi 等），一键切换
- 生成的问题自动带入保险产品全称
- 回答客观陈述条款内容，附带原文依据（source_text）

## 环境要求

- Python 3.11+
- DeepSeek / Kimi API Key

## 安装

```bash
# 克隆仓库
git clone https://github.com/caoruihua/InsureQGen.git
cd InsureQGen

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

## 配置

编辑 `config.yaml`：

```yaml
api:
  active_provider: "deepseek"  # 切换模型厂商

providers:
  deepseek:
    base_url: "https://api.deepseek.com/v1"
    model: "deepseek-chat"
    api_key: "sk-your-key-here"
  kimi:
    base_url: "https://api.moonshot.cn/v1"
    model: "moonshot-v1-8k"
    api_key: "sk-your-key-here"

generation:
  questions_per_chapter: 5   # 每章生成问答数量
  output_dir: ./output/      # 输出目录
  output_mode: separate      # separate=每个PDF单独CSV，merged=合并为一个CSV
```

## 使用

### 单文件处理

```bash
python main.py --input "/path/to/保险条款.pdf"
```

### 批量处理

```bash
python main.py --input "/path/to/pdf-folder/"
```

### 指定配置文件

```bash
python main.py --input "/path/to/保险条款.pdf" --config config.yaml
```

### 输出

- 默认输出到 `./output/` 目录
- 每个 PDF 对应一个 CSV 文件，包含三列：`question`、`expect_answer`、`source_text`

## 支持的保险类型

根据关键词自动分类，加载对应的提问模板：

| 类型 | 关键词 | 模板文件 |
|---|---|---|
| 年金险 | 年金、养老、生存金、祝寿金、两全 | `prompts/annuity.json` |
| 重疾险 | 重疾、重大疾病、轻症、中症、中度疾病 | `prompts/critical_illness.json` |
| 医疗险 | 医疗、住院、门诊、报销、百万医疗 | `prompts/medical.json` |
| 寿险 | 寿险、身故、定期寿、终身寿 | `prompts/life.json` |
| 健康险 | 健康、护理、失能 | `prompts/health.json` |
| 其他 | 未匹配到以上类型 | `prompts/base.json` |

## 项目结构

```
InsureQGen/
├── main.py                  # 主入口
├── config.yaml              # 配置文件
├── prompts/                 # 提问模板
│   ├── base.json
│   ├── annuity.json
│   ├── critical_illness.json
│   ├── health.json
│   ├── life.json
│   └── medical.json
├── src/                     # 核心模块
│   ├── pdf_parser.py        # PDF 文本提取
│   ├── policy_classifier.py # 保险类型分类
│   ├── chapter_splitter.py  # 章节切分
│   ├── prompt_manager.py    # 模板加载
│   ├── qa_generator.py      # AI 问答生成
│   └── csv_exporter.py      # CSV 导出
├── tests/                   # 测试
└── output/                  # 输出目录
```

## 开发

```bash
# 运行测试
pytest tests/ -v

# 开发分支
source venv/bin/activate
git checkout dev
```
