import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration management"""

    # API Keys
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')
    GOOGLE_BOOKS_API_KEY = os.getenv('GOOGLE_BOOKS_API_KEY', '')

    # Application Settings
    STREAMLIT_SERVER_PORT = int(os.getenv('STREAMLIT_SERVER_PORT', 8501))
    STREAMLIT_SERVER_ADDRESS = os.getenv('STREAMLIT_SERVER_ADDRESS', '0.0.0.0')

    # Google Books API Settings
    GOOGLE_BOOKS_MAX_RESULTS = int(os.getenv('GOOGLE_BOOKS_MAX_RESULTS', 3))

    @classmethod
    def is_configured(cls):
        """Check if required API keys are configured"""
        return bool(cls.ANTHROPIC_API_KEY)
