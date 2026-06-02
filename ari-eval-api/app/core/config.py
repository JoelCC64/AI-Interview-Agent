import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Settings:
    def __init__(self):
        self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
        self.DATABASE_URL = os.getenv("DATABASE_URL", "")

        raw_value = os.getenv("USE_MOCK_DB", "False")
        
        self.USE_MOCK_DB = raw_value.lower().strip() in ['true', '1', 'yes', 'on']
        

settings = Settings()