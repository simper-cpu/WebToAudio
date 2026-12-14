"""Load environment variables and define base paths for the pipeline."""

from pathlib import Path 
from dotenv import load_dotenv
import os 

BASE_DIR = Path(__file__).resolve().parent.parent 
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"
LOG_FILE = BASE_DIR / "log" / "Pipeline_log.log"

MAX_CONCURRENT_REQUESTS = int(os.getenv("MAX_CONCURRENT_REQUESTS", "3"))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "10"))
MAX_CHUNK_CHARS = int(os.getenv("MAX_CHUNK_CHARS", "1800"))
MIN_CLEAN_CHARS = int(os.getenv("MIN_CLEAN_CHARS", "500"))

