# 出院小结双向翻译器

将出院小结同时输出为**医生版**（标准医学用语）和**患者版**（通俗易懂），医生可审核后选择推送版本，减少患者重复询问，提升出院告知效率。

## 功能特性

- **双语同步输出**：一次输入，同时生成医生版和患者版
- **可读性评分**：患者版附带可读性评分，确保通俗易懂
- **多格式导出**：支持 HTML（打印样式）、Markdown、纯文本三种格式
- **批量处理**：支持 CSV 批量翻译，提升工作效率
- **结果缓存**：相同文本避免重复调用 LLM，节省成本

## 技术栈

- **Python 3.10+**：核心逻辑
- **LLM API**：OpenAI GPT / Anthropic Claude / 阿里通义千问（可配置）
- **Jinja2**：HTML 模板渲染
- **Markdown/HTML**：多格式导出

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入您的 API Key
```

### 命令行使用

**单条翻译（粘贴文本）**

```bash
python main.py --text "患者因反复胸闷入院..."
```

**单条翻译（读取文件）**

```bash
python main.py --file data/sample_discharge_summary.txt
```

**指定输出格式**

```bash
python main.py --file data/sample_discharge_summary.txt --format html --output result.html
```

### 批量处理

```bash
python tools/batch_process.py --input-csv input.csv --output-csv result.csv
```

## 项目结构

```
discharge-summary-translator/
├── data/                  # 示例数据和缓存
├── templates/             # HTML 模板
├── src/
│   ├── config.py          # 配置管理
│   ├── llm_client.py       # LLM 客户端封装
│   ├── parser.py          # 出院小结解析
│   ├── translator.py      # 双语翻译核心
│   ├── readability.py     # 可读性评分
│   ├── pipeline.py        # 流程编排
│   ├── exporters/         # 多格式导出
│   ├── validators.py      # 输入验证
│   ├── cache.py           # 结果缓存
│   └── cli.py             # 命令行界面
├── tools/
│   └── batch_process.py    # 批量处理脚本
├── docs/
│   └── cli_usage.md        # CLI 使用说明
├── main.py                # 程序入口
└── requirements.txt        # Python 依赖
```

## 使用示例

输入一段出院小结，程序将输出：

```
========== 医生版（标准医学用语）==========
诊断：冠心病、不稳定型心绞痛
治疗：行冠状动脉支架置入术...
用药：阿司匹林肠溶片100mg qd...

========== 患者版（通俗易懂）==========
您这次住院主要是因为心脏血管堵塞导致胸闷。
手术中我们为您放置了一个支架来撑开血管...
出院后每天需要服用...
```

## 注意事项

- 本工具仅辅助生成出院小结内容，**最终版本须经医生审核确认**
- 患者版仅为沟通辅助，不能替代正式医疗文件
- 请妥善保管 API Key，不要提交到代码仓库

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
