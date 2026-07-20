"""
database.py — one shared SQLAlchemy engine + table creation.

WHY SQLAlchemy: it gives pandas a direct bridge to PostgreSQL
(df.to_sql / pd.read_sql) while we still write plain SQL we can explain.
No ORM magic — just an engine and SQL strings.
"""
from sqlalchemy import create_engine, text
from app.config import DATABASE_URL

# echo=False keeps logs quiet; one engine is shared by every script
engine = create_engine(DATABASE_URL, echo=False)


def init_tables():
    """Create all tables if they don't exist. Safe to run many times."""
    ddl = [
        # Raw daily candles from yFinance
        """
        CREATE TABLE IF NOT EXISTS prices (
            ticker  VARCHAR(10) NOT NULL,
            date    DATE        NOT NULL,
            open    FLOAT, high FLOAT, low FLOAT, close FLOAT,
            volume  BIGINT,
            PRIMARY KEY (ticker, date)
        )
        """,
        # Model predictions on the test set (drives the React charts)
        """
        CREATE TABLE IF NOT EXISTS forecasts (
            id         SERIAL PRIMARY KEY,
            ticker     VARCHAR(10) NOT NULL,
            date       DATE        NOT NULL,
            model      VARCHAR(20) NOT NULL,   -- 'lstm' or 'transformer'
            actual     FLOAT,
            predicted  FLOAT
        )
        """,
        # REAL measured numbers from every training run — resume source of truth
        """
        CREATE TABLE IF NOT EXISTS model_metrics (
            id            SERIAL PRIMARY KEY,
            model         VARCHAR(20) NOT NULL,
            ticker        VARCHAR(10) NOT NULL,
            trained_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            epochs        INT,
            train_loss    FLOAT,
            val_loss      FLOAT,
            rmse          FLOAT,
            mae           FLOAT,
            mape          FLOAT,
            train_seconds FLOAT
        )
        """,
        # Chat history for the RAG assistant (Phase 5)
        """
        CREATE TABLE IF NOT EXISTS chat_history (
            id         SERIAL PRIMARY KEY,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            question   TEXT,
            answer     TEXT
        )
        """,
    ]
    with engine.begin() as conn:          # begin() = auto-commit at the end
        for statement in ddl:
            # SQLite (sandbox testing) doesn't know SERIAL; swap it transparently
            if engine.dialect.name == "sqlite":
                statement = statement.replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
            conn.execute(text(statement))
    print(f"Tables ready on {engine.dialect.name}.")


if __name__ == "__main__":
    init_tables()
