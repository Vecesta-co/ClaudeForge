# Constructed and Owned by Vecêstá.co | ClauseForge | Apache 2.0

# Quickstart Guide

## 🐳 Path 1: Docker (Fastest)
The entire stack can be launched with one command:
```bash
docker compose -f docker/docker-compose.ollama.yml up
```
Wait for the Mistral model to download, then visit `http://localhost:8000` in your browser.

## 📦 Path 2: Pip Install
If you have [Ollama](https://ollama.ai) installed and running locally:
```bash
pip install clauseforge
ollama pull mistral
# Analyze a contract via CLI
clauseforge analyze my_contract.pdf
```

## 🛠 Path 3: Development from Source
```bash
git clone https://github.com/vecesta-co/clauseforge
cd clauseforge
./scripts/setup_dev.sh
source venv/bin/activate
clauseforge serve
```

### First Example
To analyze a contract and see the results in your terminal:
```bash
clauseforge analyze docs/samples/nda.pdf --provider ollama --counterparty
```
This will print a color-coded table of clauses and simulate a negotiation.
