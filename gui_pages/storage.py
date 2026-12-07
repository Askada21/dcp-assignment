"""Shared storage paths and SQLite connection (no widgets)."""
import sqlite3
from pathlib import Path

# This module is in gui_pages/, so parent.parent is the project folder.
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "study_tracker.db"
CSV_PATH = BASE_DIR / "data" / "study_tracker.csv"

def get_connection():
    """Open the existing database; do not silently create an empty one."""
    if not DB_PATH.is_file():
        raise FileNotFoundError("Study tracker database not found.")
    return sqlite3.connect(DB_PATH)
