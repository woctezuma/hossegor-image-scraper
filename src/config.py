import logging
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_FOLDER = PROJECT_ROOT / "data"
IMAGE_FNAME = DATA_FOLDER / "images.json"
DOWNLOAD_FNAME = DATA_FOLDER / "downloads.json"
CATEGORY_FNAME = DATA_FOLDER / "categories.json"
MAIN_CATEGORY_FNAME = DATA_FOLDER / "main_categories.json"

DISPLAY_THRESHOLD = 10
REQUEST_TIMEOUT = 30
REQUEST_DELAY = 1.0
MAX_RETRIES = 2
RETRY_BACKOFF = 0.5
SAVE_INTERVAL = 10
LOG_LEVEL = logging.INFO
