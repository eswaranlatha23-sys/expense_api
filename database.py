"""Part D: open a PostgreSQL connection using DATABASE_URL from .env."""

import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv(Path(__file__).parent / ".env")
DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection() -> psycopg.Connection:
    """A connection whose rows come back as dicts."""
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not set. Copy .env.example to .env and fill in your password.")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)
