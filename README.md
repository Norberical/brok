# Brok

Brok is a coding agent built from scratch in Python using raw HTTP calls to the OpenAI Chat Completions API (no SDKs, no frameworks).

## Features

- Interactive chat REPL
- Multi-turn conversation memory
- System prompt identity + behavior
- Agentic tool loop (tool call → execute → return result → continue)
- Tools:
  - `list_files`
  - `read_file`
  - `run_bash`
  - `edit_file`

## Requirements

- Python 3.10+
- OpenAI API key (or OpenAI-compatible endpoint)

## Setup

1. Create and fill `.env`:

```env
OPENAI_API_KEY=your-api-key-here
# OPENAI_BASE_URL=https://api.openai.com/v1
# MODEL_NAME=gpt-4o
```

2. Run:

```bash
python3 agent.py
```

## Usage

Start the REPL and ask things like:

- "What files are in the current directory?"
- "Read agent.py"
- "Run bash: ls -la"
- "Replace X with Y in file Z"

## Notes

- `.env` is gitignored — never commit secrets.
- Built incrementally as a learning project to understand how coding agents work under the hood.
