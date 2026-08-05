# Run Instructions

## Prerequisites
- Python 3.12+
- Ollama installed locally

## Setup
1. ollama pull phi3
2. ollama serve
3. cd spacemind-ai
4. python3.12 -m venv venv
5. source venv/bin/activate
6. pip install -r requirements.txt
7. cp .env.example .env

## Run
Terminal 1: python -m app.main
Terminal 2: streamlit run dashboard/app.py
