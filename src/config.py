import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

DB_PATH = os.getenv('DB_PATH', 'civiclog.db')
TIME_UNIT = os.getenv('TIME_UNIT', 'hours')

def get_db_path():
    return Path(DB_PATH)
