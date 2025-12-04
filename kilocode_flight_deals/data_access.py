# kilocode_flight_deals/data_access.py

import sqlite3
from pathlib import Path
from typing import List, Tuple
import pandas as pd

# Path to the DB in the repo root
DB_PATH = Path(__file__).resolve().parents[1] / "flights.db"


def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def get_sample_rows(limit: int = 10) -> pd.DataFrame:
    """
    Return the first `limit` rows from the flights table.
    Adjust the table name if yours is different.
    """
    with get_connection() as conn:
        try:
            df = pd.read_sql_query(
                f"SELECT * FROM flights LIMIT {limit}", conn  # change 'flights' if needed
            )
        except Exception as e:
            # Helpful for debugging if table name/columns differ
            raise RuntimeError(f"Error reading flights table: {e}")
    return df


def get_unique_origins() -> List[str]:
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT DISTINCT origin FROM flights ORDER BY origin", conn
        )
    return df["origin"].dropna().tolist()


def get_unique_destinations() -> List[str]:
    with get_connection() as conn:
        df = pd.read_sql_query(
            "SELECT DISTINCT destination FROM flights ORDER BY destination", conn
        )
    return df["destination"].dropna().tolist()


def get_flights_for_route(origin: str, destination: str) -> pd.DataFrame:
    """
    Return all flights for a given origin–destination route.
    Uses actual schema columns: departure_date, price_usd, airline, etc.
    """
    query = """
        SELECT *
        FROM flights
        WHERE origin = ? AND destination = ?
        ORDER BY departure_date
    """
    with get_connection() as conn:
        df = pd.read_sql_query(query, conn, params=(origin, destination))
    return df

def get_airline_price_summary(origin: str, destination: str) -> pd.DataFrame:
    """
    Average price per airline for a given route.
    """
    query = """
        SELECT airline, AVG(price_usd) AS avg_price_usd, COUNT(*) AS num_flights
        FROM flights
        WHERE origin = ? AND destination = ?
        GROUP BY airline
        ORDER BY avg_price_usd
    """
    with get_connection() as conn:
        df = pd.read_sql_query(query, conn, params=(origin, destination))
    return df

def get_stops_distribution(origin: str, destination: str) -> pd.DataFrame:
    """
    Count of flights by number of stops for a given route.
    """
    query = """
        SELECT stops, COUNT(*) AS num_flights
        FROM flights
        WHERE origin = ? AND destination = ?
        GROUP BY stops
        ORDER BY stops
    """
    with get_connection() as conn:
        df = pd.read_sql_query(query, conn, params=(origin, destination))
    return df
   

