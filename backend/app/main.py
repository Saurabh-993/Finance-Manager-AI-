from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
import pandas as pd
from app.database import engine
from app.config import TICKERS

app = FastAPI(title="Finance Manager AI")

# Allow React frontend to fetch data
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Finance Manager AI API is running"}

@app.get("/tickers")
def get_tickers():
    """Returns the list of supported tickers."""
    return {"tickers": TICKERS}

@app.get("/forecast/{ticker}")
def get_forecast(ticker: str):
    """
    Returns the actual vs predicted prices for both models for a specific ticker.
    This drives the main React chart.
    """
    if ticker not in TICKERS:
        raise HTTPException(status_code=404, detail="Ticker not found")

    query = text("""
        SELECT date, model, actual, predicted
        FROM forecasts
        WHERE ticker = :ticker
        ORDER BY date ASC
    """)
    
    # Use pandas to easily fetch and format the data
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params={"ticker": ticker})
        
    if df.empty:
        fallback_query = text("""
            SELECT date, close as actual
            FROM prices
            WHERE ticker = :ticker
            ORDER BY date ASC
        """)
        with engine.connect() as conn:
            fallback_df = pd.read_sql(fallback_query, conn, params={"ticker": ticker})
            
        if fallback_df.empty:
            return {"data": []}
            
        # Convert date to string for JSON serialization
        fallback_df['date'] = fallback_df['date'].astype(str)
        return {"data": fallback_df.to_dict(orient="records")}

    # The DB has rows like: [date, model='lstm', actual, predicted]
    # and [date, model='transformer', actual, predicted]
    # We want to pivot this so React Recharts can consume it easily:
    # { date: "2026-07-17", actual: 150, lstm: 149, transformer: 151 }
    
    # Convert date to string for JSON serialization
    df['date'] = df['date'].astype(str)
    
    chart_data = []
    # Group by date
    for date, group in df.groupby('date'):
        entry = {"date": date}
        # Actual is the same for both models on a given date, just take the first one that is not null
        actual_val = group['actual'].dropna().iloc[0] if not group['actual'].dropna().empty else None
        if actual_val is not None:
            entry["actual"] = actual_val
            
        for _, row in group.iterrows():
            if pd.notna(row['predicted']):
                entry[row['model']] = row['predicted']
                
        chart_data.append(entry)

    # Ensure it's sorted by date chronologically
    chart_data = sorted(chart_data, key=lambda x: x['date'])
    return {"data": chart_data}

@app.get("/metrics")
def get_metrics():
    """
    Returns the latest performance metrics for both models.
    """
    query = text("""
        SELECT model, ticker, rmse, mae, mape, train_seconds, epochs
        FROM model_metrics
        ORDER BY trained_at DESC
    """)
    
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)
        
    if df.empty:
        return {"metrics": []}
        
    # We just want the most recent row for each model
    latest_metrics = df.drop_duplicates(subset=['model'], keep='first')
    
    return {"metrics": latest_metrics.to_dict(orient="records")}

# --- Phase 5: RAG Chatbot Endpoint ---
from pydantic import BaseModel

class ChatRequest(BaseModel):
    question: str

@app.post("/chat")
def chat_endpoint(req: ChatRequest):
    # Import inside the endpoint so we don't block server startup
    # while the sentence-transformer model loads into memory
    from app.rag import get_answer
    
    try:
        answer = get_answer(req.question)
        
        # Log the interaction into the chat_history table
        with engine.begin() as conn:
            conn.execute(
                text("INSERT INTO chat_history (question, answer) VALUES (:q, :a)"),
                {"q": req.question, "a": answer}
            )
            
        return {"answer": answer}
    except Exception as e:
        return {"answer": f"Backend Error: {str(e)}"}
