# Brok

openai/python coding agent built from scratch with raw HTTP calls.

## Setup
1. Add your API key to `.env`
2. Key URL: https://platform.openai.com/api-keys

## Run
`python3 agent.py`

## How it works
Agentic loop: prompt -> LLM -> tool call -> execute -> result back -> LLM -> ... -> text response

## Tools
- [x] list_files
- [x] read_file
- [ ] run_bash
- [ ] edit_file

## Structure
- `agent.py` -- main agent source
- `.env` -- API key (gitignored)
