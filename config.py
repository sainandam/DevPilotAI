import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

LOGS_DIR = BASE_DIR / "logs"
REPORTS_DIR = BASE_DIR / "reports"
CACHE_DIR = BASE_DIR / "cache"
DATA_DIR = BASE_DIR / "data"
WORKFLOWS_DIR = BASE_DIR / "workflows"
PROMPTS_DIR = BASE_DIR / "prompts"

for directory in [LOGS_DIR, REPORTS_DIR / "html", REPORTS_DIR / "json", CACHE_DIR, WORKFLOWS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

COMMAND_TIMEOUT = int(os.getenv("COMMAND_TIMEOUT", "300"))
MAX_RECOVERY_ATTEMPTS = int(os.getenv("MAX_RECOVERY_ATTEMPTS", "3"))
DRY_RUN = os.getenv("DRY_RUN", "false").lower() == "true"
