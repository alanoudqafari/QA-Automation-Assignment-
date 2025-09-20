import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BASE_URL = "https://dummyjson.com"
    # Use the correct credentials from DummyJSON documentation
    USERNAME = os.getenv('API_USERNAME', 'emilys')
    PASSWORD = os.getenv('API_PASSWORD', 'emilyspass')
    TIMEOUT = int(os.getenv('API_TIMEOUT', '10'))