import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Application configuration settings"""
    
    # API Keys
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    
    # Model Configuration
    GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
    GEMINI_EMBEDDING_MODEL = os.getenv("GEMINI_EMBEDDING_MODEL", "models/embedding-001")
    
    # App Configuration
    APP_TITLE = os.getenv("APP_TITLE", "Talent Matching Agent")
    MAX_CANDIDATES = int(os.getenv("MAX_CANDIDATES", "10"))
    
    # Matching Thresholds
    MIN_MATCH_SCORE = 0.5
    SKILL_WEIGHT = 0.6
    EXPERIENCE_WEIGHT = 0.4
    
    @classmethod
    def validate(cls):
        """Validate required settings"""
        if not cls.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY is required")
        if not cls.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is required")
        return True

settings = Settings()