#!/usr/bin/env python3
"""Database module for SQLite operations and schema management."""

import sqlite3
import pandas as pd
from datetime import date, datetime
from pathlib import Path
from typing import List, Dict, Optional

DATABASE_PATH = Path("market_data.db")

def get_connection() -> sqlite3.Connection:
    """Return SQLite connection with row_factory = sqlite3.Row."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db() -> None:
    """Create tables and indexes if they don't exist."""
    with get_connection() as conn:
        # Create the main table for index data
        conn.execute("""
            CREATE TABLE IF NOT EXISTS index_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                symbol TEXT NOT NULL,           -- ^NSEI, ^NSEBANK, ^BSESN
                date DATE NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(symbol, date)            -- Prevent duplicates
            )
        """)

        # Create index for performance
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_symbol_date
            ON index_data(symbol, date)
        """)

        conn.commit()
        print("✅ Database initialized successfully")

def get_max_date(symbol: str) -> Optional[date]:
    """Get the most recent date we have data for."""
    with get_connection() as conn:
        result = conn.execute("""
            SELECT MAX(date) as max_date
            FROM index_data
            WHERE symbol = ?
        """, (symbol,)).fetchone()

        if result and result["max_date"]:
            return datetime.strptime(result["max_date"], "%Y-%m-%d").date()
        return None

def get_min_date(symbol: str) -> Optional[date]:
    """Get the earliest date we have data for."""
    with get_connection() as conn:
        result = conn.execute("""
            SELECT MIN(date) as min_date
            FROM index_data
            WHERE symbol = ?
        """, (symbol,)).fetchone()

        if result and result["min_date"]:
            return datetime.strptime(result["min_date"], "%Y-%m-%d").date()
        return None

def insert_ohlc_data(symbol: str, df: pd.DataFrame) -> int:
    """Insert dataframe, return rows inserted. Use INSERT OR IGNORE."""
    if df.empty:
        return 0

    # Handle multi-level column names from yfinance
    if isinstance(df.columns, pd.MultiIndex):
        # Flatten multi-level columns (e.g., ('Open', '^NSEI') -> 'Open')
        df = df.droplevel(1, axis=1)

    # Prepare data for insertion
    records = []
    for idx, row in df.iterrows():
        # Handle both datetime index and regular index
        trade_date = idx.date() if hasattr(idx, 'date') else idx

        # Safely extract values, handling potential NaN
        volume_val = row.get('Volume', 0)
        volume = int(volume_val) if pd.notna(volume_val) else 0

        records.append((
            symbol,
            trade_date.strftime("%Y-%m-%d"),
            float(row['Open']),
            float(row['High']),
            float(row['Low']),
            float(row['Close']),
            volume
        ))

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.executemany("""
            INSERT OR IGNORE INTO index_data
            (symbol, date, open, high, low, close, volume)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, records)

        rows_inserted = cursor.rowcount
        conn.commit()
        return rows_inserted

def query_last_n_days(symbol: str, n: int) -> List[Dict]:
    """Get last n trading days of data, ordered by date DESC."""
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT symbol, date, open, high, low, close, volume, created_at
            FROM index_data
            WHERE symbol = ?
            ORDER BY date DESC
            LIMIT ?
        """, (symbol, n))

        return [dict(row) for row in cursor.fetchall()]

def query_date_range(symbol: str, start: date, end: date) -> List[Dict]:
    """Get data for specific date range."""
    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT symbol, date, open, high, low, close, volume, created_at
            FROM index_data
            WHERE symbol = ? AND date >= ? AND date <= ?
            ORDER BY date ASC
        """, (symbol, start.strftime("%Y-%m-%d"), end.strftime("%Y-%m-%d")))

        return [dict(row) for row in cursor.fetchall()]

def get_data_info(symbol: str) -> Dict:
    """Get data information for a symbol (min/max dates, count)."""
    with get_connection() as conn:
        result = conn.execute("""
            SELECT
                COUNT(*) as total_records,
                MIN(date) as earliest_date,
                MAX(date) as latest_date,
                MAX(created_at) as last_updated
            FROM index_data
            WHERE symbol = ?
        """, (symbol,)).fetchone()

        return dict(result) if result else {}

def get_all_symbols() -> List[str]:
    """Get all unique symbols in the database."""
    with get_connection() as conn:
        cursor = conn.execute("SELECT DISTINCT symbol FROM index_data ORDER BY symbol")
        return [row[0] for row in cursor.fetchall()]

def delete_symbol_data(symbol: str) -> int:
    """Delete all data for a symbol. Returns number of rows deleted."""
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM index_data WHERE symbol = ?", (symbol,))
        deleted_count = cursor.rowcount
        conn.commit()
        return deleted_count

# Test function
def test_db_operations():
    """Test basic database operations."""
    print("Testing database operations...")

    # Initialize database
    init_db()

    # Test sample data insertion
    sample_data = pd.DataFrame({
        'Open': [25000.0, 25100.0],
        'High': [25200.0, 25300.0],
        'Low': [24900.0, 25000.0],
        'Close': [25100.0, 25250.0],
        'Volume': [1000000, 1100000]
    }, index=[date(2025, 12, 10), date(2025, 12, 11)])

    # Insert test data
    rows_inserted = insert_ohlc_data("^NSEI", sample_data)
    print(f"Inserted {rows_inserted} rows")

    # Test queries
    max_date_result = get_max_date("^NSEI")
    min_date_result = get_min_date("^NSEI")
    print(f"Date range: {min_date_result} to {max_date_result}")

    # Get last n days
    recent_data = query_last_n_days("^NSEI", 2)
    print(f"Retrieved {len(recent_data)} recent records")

    # Get data info
    info = get_data_info("^NSEI")
    print(f"Data info: {info}")

    print("✅ Database tests completed successfully")

if __name__ == "__main__":
    test_db_operations()