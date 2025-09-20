import os
from dotenv import load_dotenv
load_dotenv()

API_BASE = "https://dummyjson.com"
API_LOGIN = "/auth/login"
API_ME = "/auth/me"

API_USERNAME = os.getenv("API_USERNAME", "emilys")
API_PASSWORD = os.getenv("API_PASSWORD", "emilyspass")
# --- UI ---
import os
from dotenv import load_dotenv
load_dotenv()
UI_BASE = os.getenv("UI_BASE", "https://sdaia.gov.sa")