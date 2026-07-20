# Finance Manager AI 📈🤖

![Project Showcase](https://img.shields.io/badge/Status-Complete-brightgreen)
![Tech Stack](https://img.shields.io/badge/Stack-Python%20%7C%20FastAPI%20%7C%20React%20%7C%20PostgreSQL-blue)

A full-stack, AI-powered financial market forecasting engine and interactive Retrieval-Augmented Generation (RAG) chatbot.

This system ingests 5 years of daily market data, uses deep learning to predict future stock prices, and provides a real-time conversational interface to interrogate the model's metrics and predictions using a locally-embedded RAG pipeline.

---

## ✨ Key Features

1. **End-to-End Deep Learning Pipeline**
   - Automatically ingests 5 years (6,275 rows) of historical OHLCV market data via `yfinance`.
   - Preprocesses data using custom MinMax scaling and rolling windows to prevent data leakage.
   - Built and trained two separate Neural Networks (LSTM and Transformer) from scratch using TensorFlow/Keras.
2. **Architecture Shift (LSTM → Transformer)**
   - Overcame the Vanishing Gradient problem inherent in LSTMs on long sequences by implementing a custom Attention-based Transformer model with a residual forecast head.
   - **Result:** The Transformer achieved an **RMSE of $4.48** and a **MAPE of 1.26%** on unseen test data, representing a **73.38% improvement** over the LSTM baseline.
3. **Conversational AI (RAG Chatbot)**
   - Converts raw PostgreSQL database rows (metrics, prices, predictions) into plain-English facts.
   - Embeds facts locally using `sentence-transformers` (all-MiniLM-L6-v2) and calculates cosine similarity to retrieve the most mathematically relevant data.
   - Feeds contextual data to the Groq LLM API to provide zero-hallucination answers to user queries.
4. **Full-Stack Dashboard**
   - **Backend:** Lightning-fast REST API built with FastAPI and Uvicorn.
   - **Frontend:** Premium, responsive React interface styled with Tailwind CSS, featuring Recharts data visualization and an interactive Day/Night mode toggle.
   - **Database:** Uses PostgreSQL as the single source of truth for raw data, generated forecasts, model metrics, and chat history (with SQLite fallback for local sandboxing).

---

## 🛠️ Technology Stack

- **Machine Learning:** Python, TensorFlow, Keras, Scikit-learn, Pandas, NumPy
- **Backend API:** FastAPI, Uvicorn, SQLAlchemy, PostgreSQL
- **RAG / NLP:** Groq LLM API, `sentence-transformers`
- **Frontend UI:** React, Vite, Tailwind CSS, Recharts
- **Tooling:** `uv` (ultra-fast Rust package manager)

---

## 🚀 Quick Start (Local Setup)

### 1. Backend & Machine Learning
```bash
# Create a virtual environment using uv
uv venv venv --python 3.12
venv\Scripts\activate

# Install dependencies
uv pip install -r backend/requirements.txt
uv pip install groq sentence-transformers

# Run the backend API
cd backend
python -m uvicorn app.main:app --reload
```
*(Ensure you have a `.env` file with `DATABASE_URL` and `GROQ_API_KEY` defined).*

### 2. Frontend
```bash
# In a separate terminal
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser to view the dashboard and interact with the AI.
