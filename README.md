# 🌍 Country Info Agent

AI-powered country information agent built with **LangGraph**, **Groq LLM**, and the **REST Countries API**.  
Ask natural language questions about any country and get instant answers about its capital, population, and currency.

---

## Features

- Natural language question understanding via Groq LLM (Llama 3.1)
- 3-step agent pipeline: **Intent Parsing → API Call → Answer Synthesis**
- Live data from REST Countries API
- REST API via FastAPI with auto-generated Swagger docs
- Environment-based configuration

---

## Architecture

```
User Question
      │
      ▼
┌────────────────────┐
│ 1. Intent Parser   │  Groq LLM extracts country & fields
└────────┬───────────┘
         ▼
┌────────────────────┐
│ 2. Tool Invocation │  Calls REST Countries API
└────────┬───────────┘
         ▼
┌────────────────────┐
│ 3. Answer Synthesis│  Formats human-readable response
└────────┬───────────┘
         ▼
    Final Answer
```

---

## Tech Stack

| Component        | Technology                          |
|-----------------|-------------------------------------|
| Agent Framework  | LangGraph                           |
| LLM              | Groq (Llama 3.1 8B)                |
| Data Source       | REST Countries API                  |
| Backend API      | FastAPI + Uvicorn                   |
| Config           | python-dotenv                       |

---

## Prerequisites

- **Python 3.11+**
- **Groq API Key** (free) — get it at [console.groq.com/keys](https://console.groq.com/keys)
    
    Login to this site(https://console.groq.com/keys) , create your own api key through create api key option 

---

## Installation

```bash
# 1. Clone the repo
git clone <repository-url>
cd country-agent

Run all the following commands inside the country-agent project directory.

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate        # Linux/macOS
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment

## Configuration

Add your API key in the `.env` file:

```env
GROQ_API_KEY=gsk_your_key_here
```

> **Note:** Never commit `.env` to version control.
cp .env.example .env
# Edit .env and add your Groq API key
---

## Usage

### CLI

```bash
python main.py
```

```
Ask a question about a country: What is the capital of Japan?

Answer:
The capital of Japan is Tokyo.
```

#
## Deployment (Docker)
Now create a 'Dockerfile' in the same directory 
```dockerfile
```Paste the following code in that

FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]
```

##Run the following commands
```bash
docker build -t country-agent .
docker run -p 8001:8001 --env-file .env country-agent
```

---

---

## API Endpoints

| Method | Endpoint  | Description            |
|--------|----------|------------------------|
| GET    | `/`       | Welcome message        |
| GET    | `/health` | Health check           |
| POST   | `/ask`    | Ask a country question |
| GET    | `/docs`   | Swagger UI             |

---

## Project Structure

```
country-agent/
├── .env                 # Environment variables
├── .env.example         # Env template
├── .gitignore
├── requirements.txt
├── README.md
├── main.py              # CLI entry point
├── api.py               # FastAPI REST API
├── graph/
│   ├── state.py         # Agent state schema
│   ├── graph.py         # LangGraph workflow builder
│   └── nodes.py         # Node functions (intent, tool, answer)
├── llm/
│   ├── intent_parser.py # LLM-based intent extraction
│   └── answer.py        # Answer formatting
└── tools/
    └── country_api.py   # REST Countries API client
```

---


## Troubleshooting

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| `GroqError: api_key must be set` | Add `GROQ_API_KEY` to `.env` file |
| `429 - insufficient_quota` | Get a new key from [Groq Console](https://console.groq.com/keys) |
| API returns `None` | Check country name spelling |

---
