# Finance Manager AI — Setup Guide

## Folder structure

```
FinanceManager_AI/
├── backend/
│   ├── requirements.txt        # all Python dependencies
│   ├── .env                    # your secrets (NOT committed) — copy from .env.example
│   ├── .env.example            # template for .env
│   ├── app/                    # FastAPI web layer (Phase 4)
│   │   ├── config.py           # loads .env, central settings
│   │   ├── database.py         # one shared SQLAlchemy engine
│   │   └── main.py             # FastAPI app + endpoints
│   └── ml/                     # all data & ML scripts (run top to bottom)
│       ├── fetch_data.py       # 1) yFinance → PostgreSQL + CSV backup
│       ├── eda.py              # 2) EDA plots → outputs/plots/
│       ├── preprocess.py       # 3) scaling + sliding windows (Phase 2)
│       ├── train_lstm.py       # 4) LSTM baseline (Phase 2)
│       ├── train_transformer.py# 5) Transformer (Phase 3)
│       └── compare_models.py   # 6) real comparison + plots (Phase 3)
├── frontend/                   # React app (Phase 4)
├── data/                       # CSV cache of raw downloads
├── outputs/
│   ├── plots/                  # portfolio-ready chart images
│   └── metrics/                # REAL measured numbers (JSON) — resume source of truth
├── EXPLAIN.md                  # every concept + STAR story + interview Q&A (Phase 6)
└── README.md
```

## One-time setup (Windows)

```powershell
cd C:\Code_projects\FinanceManager_AI\backend

# 1. Virtual environment (use Python 3.10–3.12; TensorFlow needs it)
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. PostgreSQL database (psql is in your Postgres bin folder)
psql -U postgres -c "CREATE DATABASE finance_ai;"

# 4. Secrets file
copy .env.example .env
# then edit .env and put your real Postgres password (and later your Groq key)
```

## Run order (each phase)

```powershell
# Phase 1 — data + EDA (screenshot-able immediately)
python ml\fetch_data.py
python ml\eda.py

# Phase 2 — LSTM
python ml\preprocess.py
python ml\train_lstm.py

# Phase 3 — Transformer + comparison
python ml\train_transformer.py
python ml\compare_models.py

# Phase 4 — serve it
uvicorn app.main:app --reload          # backend  → http://localhost:8000
cd ..\frontend && npm install && npm run dev   # frontend → http://localhost:5173
```

## 3-day plan (screenshots earliest)

| Day | What you get | Screenshot-able output |
|-----|--------------|------------------------|
| 1 | Data pipeline → Postgres, EDA plots, working LSTM with real metrics | 4 EDA charts + LSTM actual-vs-predicted chart |
| 2 | Transformer, real LSTM-vs-Transformer comparison, FastAPI + React charts | comparison chart + live React dashboard |
| 3 | RAG chat (Groq), polish, docs, resume bullets | chat UI answering market questions |
