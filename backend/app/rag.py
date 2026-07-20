import os
import json
import numpy as np
from sqlalchemy import text
from sentence_transformers import SentenceTransformer
from groq import Groq
from app.database import engine
from dotenv import load_dotenv

load_dotenv()

# We initialize these globally so they stay in memory between requests
try:
    print("Loading SentenceTransformer model (this takes a moment the first time)...")
    embedder = SentenceTransformer('all-MiniLM-L6-v2')
    groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))
except Exception as e:
    print(f"Warning: RAG initialization failed. Did you set GROQ_API_KEY? Error: {e}")
    embedder = None
    groq_client = None

def generate_facts():
    """Extracts the latest metrics and predictions from PostgreSQL into plain English sentences."""
    facts = []
    
    try:
        with engine.connect() as conn:
            # 1. Get Model Performance Metrics
            metrics_query = text("SELECT model, rmse, mae, mape FROM model_metrics")
            metrics_df = conn.execute(metrics_query).fetchall()
            for row in metrics_df:
                facts.append(f"The {row[0].upper()} model achieved an RMSE of ${row[1]:.2f}, an MAE of ${row[2]:.2f}, and a MAPE of {row[3]:.2f}%.")
                
            # 2. Get latest predictions for AAPL
            forecast_query = text("""
                SELECT date, model, predicted 
                FROM forecasts 
                WHERE ticker='AAPL' 
                ORDER BY date DESC 
                LIMIT 10
            """)
            forecast_df = conn.execute(forecast_query).fetchall()
            for row in forecast_df:
                if row[2] is not None:
                    facts.append(f"On {row[0]}, the {row[1].upper()} model predicted AAPL closing price to be ${row[2]:.2f}.")
                    
            # 3. Get latest actual prices
            prices_query = text("""
                SELECT ticker, date, close 
                FROM prices 
                ORDER BY date DESC 
                LIMIT 5
            """)
            prices_df = conn.execute(prices_query).fetchall()
            for row in prices_df:
                facts.append(f"The actual closing price for {row[0]} on {row[1]} was ${row[2]:.2f}.")
                
    except Exception as e:
        print(f"Error generating facts from DB: {e}")
        
    return facts

def cosine_similarity(v1, v2):
    return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

def get_answer(question: str) -> str:
    if not embedder or not groq_client:
        return "System Error: Chat is not initialized. Please ensure your GROQ_API_KEY is set in backend/.env and restart the server."

    facts = generate_facts()
    if not facts:
        return "I couldn't find any data in the database to draw from."
        
    # 1. Embed the facts and the query
    fact_embeddings = embedder.encode(facts)
    q_emb = embedder.encode([question])[0]
    
    # 2. Compute cosine similarity
    similarities = [cosine_similarity(q_emb, f_emb) for f_emb in fact_embeddings]
    
    # 3. Retrieve Top-K (top 5 facts)
    top_indices = np.argsort(similarities)[-5:][::-1]
    context = "\n".join([f"- {facts[i]}" for i in top_indices])
    
    # 4. Generate Answer using Groq
    system_prompt = f"""You are Finance Manager AI, a highly intelligent financial assistant built by Saurabh.
You must answer the user's question using ONLY the provided facts retrieved from our database.
Do not hallucinate numbers. Keep your answer concise, professional, and directly address the user's question.
If the answer is not contained within the facts, clearly state that you do not have the data.

RETRIEVED FACTS:
{context}
"""

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            temperature=0.1
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Groq API Error: {str(e)}"
