# Local LLM Document Analyzer

Analyze documents using local LLMs via Ollama. No external API calls required.

## Prerequisites

### 1. Install Ollama

```bash
# macOS
curl -fsSL https://ollama.com/install.sh | sh

# Or download from: https://ollama.com/download
```

### 2. Pull the Model

```bash
# Pull qwen2.5 14b parameter model
ollama pull qwen2.5:14b

# Verify it's available
ollama list
```

### 3. Start Ollama Server

```bash
# Start Ollama (runs on http://localhost:11434)
ollama serve
```

## Installation

Install required Python dependencies:

```bash
uv add requests pydantic
```

## Usage

### Basic Usage

Run the analyzer on documents in `docling/output`:

```bash
uv run python local_llm/analyzer.py
```

This will:
1. Read the markdown file from `docling/output/converted_document.md`
2. Send it to the local Ollama instance
3. Generate a summary using qwen2.5:14b
4. Save results to `local_llm/results/`

### Output

Results are saved in two formats:
- `local_llm/results/summary.json` - Full JSON response with metadata
- `local_llm/results/summary.txt` - Plain text summary

## Configuration

Edit the following in `analyzer.py`:

```python
# Model selection
model_name = "qwen2.5:14b"  # Change to any Ollama model

# Temperature (0.0 = deterministic, 2.0 = very creative)
temperature = 0.7

# Custom prompt
summarization_prompt = "Your custom analysis prompt here"
```

## Available Models

Check available Ollama models:

```bash
ollama list
```

Some popular options:
- `qwen2.5:14b` - High quality, balanced performance (recommended)
- `qwen2.5:7b` - Faster, less memory
- `llama3.1:8b` - Good general purpose
- `mistral:7b` - Fast and capable

Pull new models:

```bash
ollama pull <model-name>
```

## Troubleshooting

### "Cannot connect to Ollama"

Ensure Ollama is running:

```bash
ollama serve
```

### Model not found

Pull the model first:

```bash
ollama pull qwen2.5:14b
```

### Out of memory

Try a smaller model:

```bash
ollama pull qwen2.5:7b
```

Then update `model_name` in the script.

## Project Structure

```
local_llm/
├── analyzer.py          # Main analysis script
├── README.md           # This file
└── results/            # Output directory (auto-created)
    ├── summary.json    # JSON response with metadata
    └── summary.txt     # Plain text summary
```
