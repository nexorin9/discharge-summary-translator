# CLI 使用说明

本文档详细介绍 `出院小结双向翻译器` 的命令行使用方法。

## 目录

- [安装与配置](#安装与配置)
- [单条翻译](#单条翻译)
- [文件翻译](#文件翻译)
- [输出格式](#输出格式)
- [模型选择](#模型选择)
- [批量处理](#批量处理)
- [常见问题](#常见问题)

---

## 安装与配置

### 1. 安装依赖

```bash
cd discharge-summary-translator
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入您的 API Key
# 例如：OPENAI_API_KEY=sk-xxxxxx
```

支持以下 LLM 提供商：
- **OpenAI**：设置 `OPENAI_API_KEY`
- **Anthropic**：设置 `ANTHROPIC_API_KEY`
- **阿里通义千问**：设置 `DASHSCOPE_API_KEY`

默认使用 `gpt-4o-mini` 模型。

---

## 单条翻译

### 直接粘贴文本

使用 `--text` 参数直接输入出院小结文本：

```bash
python main.py --text "患者张伟，男，65岁，因胸痛入院..."
```

**注意**：文本长度至少需要 50 个字符。

---

## 文件翻译

### 读取文件

使用 `--file` 参数从文件读取出院小结：

```bash
python main.py --file data/sample_discharge_summary.txt
```

支持的输入文件格式：`.txt`、`.md`

### 指定文件编码

如果文件编码不是 UTF-8，可以使用 `--input-encoding` 参数：

```bash
python main.py --file data/sample_discharge_summary_gb2312.txt --input-encoding gbk
```

---

## 输出格式

### 指定输出格式

使用 `--format` 参数指定输出格式：

| 格式 | 说明 | 文件扩展名 |
|------|------|-----------|
| `html` | 带样式的 HTML，适合打印（默认） | `.html` |
| `markdown` | Markdown 格式，适合数字存档 | `.md` |
| `text` | 纯文本格式，适合短信推送 | `.txt` |

**示例**：

```bash
# 输出 HTML（默认）
python main.py --file data/sample_discharge_summary.txt

# 输出 Markdown
python main.py --file data/sample_discharge_summary.txt --format markdown

# 输出纯文本
python main.py --file data/sample_discharge_summary.txt --format text
```

### 指定输出路径

使用 `--output` 参数指定输出文件路径：

```bash
python main.py --file data/sample_discharge_summary.txt --output result.html
```

**注意**：输出文件的扩展名会自动根据 `--format` 参数调整。

---

## 模型选择

### 指定模型

使用 `--model` 参数选择 LLM 模型：

```bash
# 使用 gpt-4o-mini（默认）
python main.py --file data/sample_discharge_summary.txt --model gpt-4o-mini

# 使用 gpt-4o
python main.py --file data/sample_discharge_summary.txt --model gpt-4o

# 使用其他模型
python main.py --file data/sample_discharge_summary.txt --model claude-3-opus
```

### 常用模型推荐

| 模型 | 特点 | 适用场景 |
|------|------|----------|
| `gpt-4o-mini` | 速度快、成本低（默认） | 日常使用、大量处理 |
| `gpt-4o` | 效果更好、成本较高 | 重要文件、质量优先 |
| `claude-3-opus` | Claude 系列旗舰 | 复杂医学术语 |

---

## 批量处理

### 准备 CSV 文件

CSV 文件需要包含 `id` 和 `text` 两列：

```csv
id,text
001,患者李四，男，58岁，因反复头晕入院...
002,患者王五，女，62岁，因体检发现血糖升高...
003,患者赵六，男，45岁，因腹痛急诊入院...
```

### 执行批量处理

使用 `tools/batch_process.py` 进行批量翻译：

```bash
python tools/batch_process.py --input-csv input.csv --output-csv result.csv
```

### 批量处理参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--input-csv` | 输入 CSV 文件路径（必需） | - |
| `--output-csv` | 输出 CSV 文件路径（必需） | - |
| `--rate-limit` | 每秒请求数限制 | 1.0 |
| `--format` | 输出格式 | markdown |
| `--model` | LLM 模型名称 | gpt-4o-mini |
| `--id-column` | CSV 中 ID 列名 | id |
| `--text-column` | CSV 中文本列名 | text |
| `--verbose` | 输出详细日志 | False |

### 批量处理示例

```bash
# 基础用法
python tools/batch_process.py --input-csv input.csv --output-csv result.csv

# 提高处理速度（每秒 2 条）
python tools/batch_process.py --input-csv input.csv --output-csv result.csv --rate-limit 0.5

# 使用指定模型
python tools/batch_process.py --input-csv input.csv --output-csv result.csv --model gpt-4o

# 自定义 CSV 列名
python tools/batch_process.py --input-csv input.csv --output-csv result.csv --id-column record_id --text-column content

# 输出 HTML 格式
python tools/batch_process.py --input-csv input.csv --output-csv result.csv --format html

# 启用详细日志
python tools/batch_process.py --input-csv input.csv --output-csv result.csv --verbose
```

### 批量处理输出

批量处理完成后，会生成包含以下字段的 CSV 文件：

| 字段 | 说明 |
|------|------|
| `id` | 原始记录 ID |
| `original_text` | 原始出院小结文本 |
| `doctor_version` | 医生版（标准医学用语） |
| `patient_version` | 患者版（通俗易懂） |
| `readability_score` | 可读性评分（0-100） |
| `readability_level` | 可读性等级（较难懂/一般/较易懂） |
| `status` | 处理状态（success/validation_error/processing_error） |
| `error_message` | 错误信息（如有） |
| `cache_hit` | 是否命中缓存 |

---

## 日志与调试

### 启用详细日志

使用 `--verbose` 参数启用 DEBUG 级别日志：

```bash
python main.py --file data/sample_discharge_summary.txt --verbose
```

日志会输出到 `logs/app.log` 文件和终端。

---

## 命令组合示例

### 示例 1：快速翻译（粘贴文本，输出 HTML）

```bash
python main.py --text "患者因反复胸闷入院，入院后完善相关检查，诊断为冠心病，行冠状动脉支架置入术，术后恢复良好，予以出院。"
```

### 示例 2：文件翻译，指定格式和路径

```bash
python main.py --file data/sample_discharge_summary.txt --format markdown --output my_result.md
```

### 示例 3：使用高端模型处理重要文件

```bash
python main.py --file data/important_summary.txt --model gpt-4o --format html --output important_result.html
```

### 示例 4：批量处理大量文件

```bash
python tools/batch_process.py --input-csv discharge_summaries.csv --output-csv results.csv --rate-limit 0.5 --verbose
```

---

## 常见问题

### Q1: 文本长度有限制吗？

是的，单条文本长度需要在 50-10000 个字符之间。太短会影响翻译质量，太长可能超出模型处理能力。

### Q2: 支持哪些文件格式？

输入支持 `.txt` 和 `.md` 文件。输出支持 `html`、`markdown`、`text` 三种格式。

### Q3: 如何处理 API 调用失败？

程序内置失败重试机制（最多 2 次），单次调用超时为 60 秒。若持续失败，请检查：
- API Key 是否正确配置
- 网络连接是否正常
- API 配额是否充足

### Q4: 如何避免重复调用 LLM？

程序内置结果缓存机制。相同文本（相同 MD5 hash）会直接返回缓存结果，无需重复调用 API。

### Q5: 批量处理时如何控制速率？

使用 `--rate-limit` 参数控制每秒请求数。建议值：
- `1.0`：每秒 1 条（默认，安全稳定）
- `0.5`：每秒 2 条（较快，可能触发限流）
- `2.0`：每 2 秒 1 条（最稳定）

### Q6: 患者版可读性评分如何理解？

| 评分范围 | 等级 | 说明 |
|----------|------|------|
| 0-60 | 较难懂 | 包含较多专业术语，建议简化 |
| 60-80 | 一般 | 适度专业，大部分患者可理解 |
| 80-100 | 较易懂 | 语言通俗易懂 |

### Q7: 批量处理中断了怎么办？

批量处理支持断点续传（基于缓存）。重新运行相同输入文件，已缓存的结果会被跳过，只处理剩余部分。

### Q8: 如何查看处理日志？

日志默认保存在 `logs/app.log`。使用 `--verbose` 参数可查看更详细的调试信息：

```bash
tail -f logs/app.log
```

---

## 环境变量参考

| 变量名 | 说明 | 必需 |
|--------|------|------|
| `OPENAI_API_KEY` | OpenAI API Key | OpenAI 用户必需 |
| `ANTHROPIC_API_KEY` | Anthropic API Key | Anthropic 用户必需 |
| `DASHSCOPE_API_KEY` | 阿里通义千问 API Key | 通义千问用户必需 |
| `MODEL_NAME` | 默认模型名称 | 否（默认 gpt-4o-mini） |

---

## 技术支持

如有问题，请提交 Issue 或联系作者。
