# Running Ollama Locally (Linux Guide)

This guide explains how to install Ollama on a Linux machine, pull the embedding and LLM models referenced by this repo's `.env.example`, start the server, and run a quick test — all in one go.

> Quick links:
> - Official Ollama downloads & installer: [https://ollama.com/download](https://ollama.com/download)  
> - Ollama CLI reference (run / pull / list): [https://docs.ollama.com/cli](https://docs.ollama.com/cli)  
> - Ollama "pull" usage (examples): [https://ollama.com/library](https://ollama.com/library)

---

## Instructions

Open a terminal and run the following commands in order:

```bash
# 1. Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# 2. Pull required models (from .env.example)
ollama pull all-minilm
ollama pull llama2

# 3. Start the Ollama server
ollama serve

# 4. Run a quick test
ollama run llama2 "Hello, world!"


