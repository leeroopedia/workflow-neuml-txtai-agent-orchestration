# txtai Agent Orchestration

> Build autonomous AI agents that combine embeddings search, custom Python tools, and LLM reasoning to solve complex multi-step tasks.

## Overview

### What is this?

This project provides a ready-to-use workflow for creating AI agents with [txtai](https://github.com/neuml/txtai). An agent takes a natural-language request, decides which tools to use, executes them, observes the results, and iterates until it reaches an answer — all without you writing control-flow logic.

### Why use this?

Building an agent from scratch means wiring together an LLM, tool dispatch, conversation memory, and error handling. This workflow handles that plumbing so you can focus on defining your tools and data sources. It uses txtai's `Agent` class (built on Hugging Face [smolagents](https://huggingface.co/docs/smolagents)) to provide a battle-tested reasoning loop out of the box.

### When to use this?

Use this workflow when a task is open-ended and the exact sequence of steps depends on intermediate results. If you know the exact pipeline ahead of time, a deterministic workflow or RAG pipeline may be simpler.

**Example use cases:**
- Research assistant that searches internal documents and the web, then synthesizes an answer
- Data analysis agent that retrieves data, runs calculations, and formats results
- Customer support agent that looks up product information and applies business rules
- Multi-source fact checker that cross-references knowledge bases

---

## Quick Start

### Prerequisites

- Python 3.10+
- ~4 GB RAM for a local 4B-parameter model (less if using a cloud API)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-neuml-txtai-agent-orchestration.git
cd workflow-neuml-txtai-agent-orchestration
pip install -r requirements.txt
```

### Basic Usage

```bash
# Interactive mode — enter queries at the prompt
python scripts/run_agent.py --config config/default.yaml

# Single query mode
python scripts/run_agent.py --config config/default.yaml \
    --query "Tell me about the Roman Empire"

# Use a cloud LLM API instead of a local model
export OPENAI_API_KEY="sk-..."
python scripts/run_agent.py --config config/api_example.yaml \
    --query "What are the top news stories today?"
```

Or run the minimal quickstart directly:

```bash
python examples/quickstart.py
```

---

## Project Structure

```
workflow-neuml-txtai-agent-orchestration/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   ├── default.yaml          # Default agent configuration (local model)
│   └── api_example.yaml      # Example config for cloud LLM APIs
├── src/
│   ├── __init__.py
│   ├── agents/
│   │   ├── __init__.py
│   │   └── builder.py        # AgentBuilder: config → Agent
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── datetime_tools.py # Date/time tool
│   │   └── math_tools.py     # Calculator tool
│   └── utils/
│       ├── __init__.py
│       ├── config.py          # YAML config loader
│       └── logging_setup.py   # Logging configuration
├── scripts/
│   ├── run_agent.py           # Main entry point (interactive + single-query)
│   └── run_batch.py           # Batch query processing
└── examples/
    ├── quickstart.py          # Minimal ~30-line example
    ├── custom_tools.py        # Multiple custom tools example
    └── conversational_agent.py # Agent with memory
```

**Why this structure?** Agent orchestration is primarily about *configuring* an agent (model, tools, memory) and then *running* queries. The code is organized around these two concerns: `src/agents/` handles construction, `src/tools/` holds tool definitions, and `scripts/` provides CLI entry points. Configuration lives in `config/` so you can switch models or tool sets without touching code.

---

## Configuration

All agent behavior is controlled through YAML config files in `config/`.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `model` | LLM model path or API identifier | `"Qwen/Qwen3-4B-Instruct-2507"` |
| `max_steps` | Maximum reasoning iterations before the agent stops | `10` |
| `maxlength` | Maximum generation token length | `8192` |
| `memory` | Number of prior exchanges to retain (`null` to disable) | `null` |
| `embeddings` | List of embeddings databases (name, description, path/provider) | Wikipedia index |
| `builtin_tools` | List of built-in tool identifiers | `["websearch", "webview"]` |

### Model Options

The `model` field accepts any format supported by txtai's LLM pipeline:

| Format | Example | Notes |
|--------|---------|-------|
| Hugging Face Hub | `"Qwen/Qwen3-4B-Instruct-2507"` | Downloads and runs locally |
| GGUF (llama.cpp) | `"unsloth/model-GGUF/model-Q4_K_M.gguf"` | Quantized local inference |
| Ollama | `"ollama/llama3"` | Via LiteLLM |
| OpenAI | `"gpt-4o"` | Requires `OPENAI_API_KEY` |
| Anthropic | `"claude-sonnet-4-20250514"` | Requires `ANTHROPIC_API_KEY` |

---

## Detailed Usage

### Step-by-Step Guide

The agent orchestration workflow follows five steps:

#### 1. Prepare Embeddings Databases

Define one or more embeddings databases the agent can search. These are specified in the YAML config or added programmatically:

```yaml
# In config/default.yaml
embeddings:
  - name: "my_docs"
    description: "Searches internal documentation"
    path: "/path/to/local/embeddings"
```

Or load a remote index from Hugging Face Hub:

```yaml
embeddings:
  - name: "wikipedia"
    description: "Searches a Wikipedia database"
    provider: "huggingface-hub"
    container: "neuml/txtai-wikipedia"
```

#### 2. Define Custom Tools

Create Python functions with descriptive docstrings. The agent reads the docstring to decide when to call each tool:

```python
def get_weather(city: str) -> str:
    """Gets the current weather for a given city.

    Args:
        city: The city name to look up weather for.

    Returns:
        A string describing the current weather conditions.
    """
    # Your implementation here
    ...
```

#### 3. Assemble the Tool List

Tools are combined into a single list. txtai supports multiple tool formats:

```python
tools = [
    embeddings_dict,       # Dict with name, description, path/provider
    my_python_function,    # Callable with docstring
    "websearch",           # Built-in web search
    "webview",             # Built-in web page loader
]
```

#### 4. Configure and Create the Agent

```python
from txtai import Agent

agent = Agent(
    model="gpt-4o",
    tools=tools,
    max_steps=10,
    memory=5,  # Retain last 5 exchanges
)
```

#### 5. Execute Queries

```python
result = agent("What are the latest developments in quantum computing?")
print(result)
```

### Advanced Options

| Flag | Description |
|------|-------------|
| `--config PATH` | Path to YAML config file |
| `--query TEXT` | Run a single query and exit |
| `--maxlength N` | Override maximum generation length |
| `--log-level LEVEL` | Set logging verbosity (DEBUG, INFO, WARNING, ERROR) |

### Batch Processing

Process multiple queries from a file:

```bash
python scripts/run_batch.py \
    --config config/default.yaml \
    --input queries.txt \
    --output results.txt
```

Where `queries.txt` has one query per line.

---

## Development

### Running Syntax Checks

```bash
python -m py_compile src/agents/builder.py
python -m py_compile scripts/run_agent.py
```

### Adding a New Tool

1. Create a new file in `src/tools/` (e.g., `weather_tools.py`)
2. Define your function with type hints and a Google-style docstring
3. Export it from `src/tools/__init__.py`
4. Register it in `scripts/run_agent.py` via `builder.add_tool(your_function)`

---

## References

- [txtai GitHub Repository](https://github.com/neuml/txtai)
- [txtai Agent Documentation](https://neuml.github.io/txtai/agent/)
- [txtai Agent Configuration](https://neuml.github.io/txtai/agent/configuration)
- [smolagents Documentation](https://huggingface.co/docs/smolagents)

---

## License

Apache-2.0 — see the [txtai license](https://github.com/neuml/txtai/blob/master/LICENSE) for the upstream framework.
