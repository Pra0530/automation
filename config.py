import os
from pathlib import Path
from dotenv import load_dotenv

# Load env variables from .env
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

# Credentials
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GMAIL_ADDRESS = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
EMAIL_RECIPIENT = os.getenv("EMAIL_RECIPIENT", GMAIL_ADDRESS)

# Paths
STATE_FILE_PATH = BASE_DIR / "state.json"
STORAGE_STATE_PATH = BASE_DIR / "storage_state.json"
CHROME_USER_DATA_DIR = BASE_DIR / "chrome_user_data"
SOLUTIONS_DIR = BASE_DIR / "solutions"

# Ensure directories exist
CHROME_USER_DATA_DIR.mkdir(exist_ok=True)
SOLUTIONS_DIR.mkdir(exist_ok=True)

def validate_config():
    missing = []
    if not GEMINI_API_KEY:
        missing.append("GEMINI_API_KEY")
    if not GMAIL_ADDRESS:
        missing.append("GMAIL_ADDRESS")
    if not GMAIL_APP_PASSWORD:
        missing.append("GMAIL_APP_PASSWORD")
    
    if missing:
        raise ValueError(
            f"Missing required configuration variables in .env: {', '.join(missing)}\n"
            f"Please copy .env.example to .env and fill in the missing fields."
        )
