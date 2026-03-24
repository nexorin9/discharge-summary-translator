# Discharge Summary Bidirectional Translator

Generates both a **Physician Version** (standard medical terminology) and a **Patient Version** (plain language) of discharge summaries simultaneously. Physicians can review and select which version to send, reducing patient repeat inquiries and improving discharge communication efficiency.

## Features

- **Bilingual Synchronized Output**: Single input generates both physician and patient versions
- **Readability Score**: Patient version includes a readability score to ensure plain language
- **Multi-format Export**: Supports HTML (print styles), Markdown, and plain text formats
- **Batch Processing**: CSV batch translation support for improved work efficiency
- **Result Caching**: Avoids duplicate LLM calls for the same text, reducing costs

## Tech Stack

- **Python 3.10+**: Core logic
- **LLM API**: OpenAI GPT / Anthropic Claude / Alibaba Tongyi Qianwen (configurable)
- **Jinja2**: HTML template rendering
- **Markdown/HTML**: Multi-format export

## Quick Start

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure API Key

```bash
cp .env.example .env
# Edit .env and enter your API Key
```

### Command Line Usage

**Single Translation (paste text)**

```bash
python main.py --text "患者因反复胸闷入院..."
```

**Single Translation (read file)**

```bash
python main.py --file data/sample_discharge_summary.txt
```

**Specify Output Format**

```bash
python main.py --file data/sample_discharge_summary.txt --format html --output result.html
```

### Batch Processing

```bash
python tools/batch_process.py --input-csv input.csv --output-csv result.csv
```

## Project Structure

```
discharge-summary-translator/
├── data/                  # Sample data and cache
├── templates/             # HTML templates
├── src/
│   ├── config.py          # Configuration management
│   ├── llm_client.py       # LLM client wrapper
│   ├── parser.py          # Discharge summary parser
│   ├── translator.py      # Bilingual translation core
│   ├── readability.py     # Readability scoring
│   ├── pipeline.py        # Process orchestration
│   ├── exporters/         # Multi-format export
│   ├── validators.py      # Input validation
│   ├── cache.py           # Result caching
│   └── cli.py             # Command line interface
├── tools/
│   └── batch_process.py    # Batch processing script
├── docs/
│   └── cli_usage.md        # CLI usage guide
├── main.py                # Program entry point
└── requirements.txt        # Python dependencies
```

## Usage Example

Input a discharge summary, and the program will output:

```
========== Physician Version (Standard Medical Terminology) ==========
Diagnosis: Coronary heart disease, Unstable angina pectoris
Treatment: Coronary stent placement performed...
Medication: Aspirin enteric-coated tablets 100mg qd...

========== Patient Version (Plain Language) ==========
You were hospitalized mainly due to chest tightness caused by blocked heart blood vessels.
During surgery, we placed a stent to open up the blood vessel...
After discharge, you need to take medication daily...
```

## Notes

- This tool only assists in generating discharge summary content; **the final version must be reviewed and confirmed by a physician**
- The patient version is only for communication assistance and cannot replace official medical documents
- Please keep your API Key safe and do not commit it to the code repository

---

## Support the Author

If you find this project helpful, feel free to buy me a coffee! ☕

![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| Chain | Address |
|-------|---------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |
