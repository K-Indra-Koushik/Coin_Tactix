import os
from dotenv import load_dotenv

# Load environment variables from .env file
try:
    load_dotenv()
except Exception as e:
    print(f"Warning: Could not load .env file: {e}")
    # Set default values if .env loading fails
    os.environ.setdefault('COINGECKO_API_KEY', '')
    os.environ.setdefault('GLASSNODE_API_KEY', '')
    os.environ.setdefault('DB_HOST', 'localhost')
    os.environ.setdefault('DB_PORT', '5432')
    os.environ.setdefault('DB_NAME', 'bitcoin_analyzer')
    os.environ.setdefault('DB_USER', 'postgres')
    os.environ.setdefault('DB_PASSWORD', 'your_secure_password')
    os.environ.setdefault('SECRET_KEY', 'dev-secret-key-change-in-production')
    os.environ.setdefault('DEBUG', 'True')

class Config:
    """Configuration class for the Bitcoin Investment Agent"""
    
    # API Keys
    COINGECKO_API_KEY = os.getenv('COINGECKO_API_KEY', '')
    GLASSNODE_API_KEY = os.getenv('GLASSNODE_API_KEY', '')
    
    # Database Configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '5432')
    DB_NAME = os.getenv('DB_NAME', 'bitcoin_analyzer')
    DB_USER = os.getenv('DB_USER', 'postgres')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    
    # Database URL for SQLAlchemy
    DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    
    # Model Configuration
    MODEL_UPDATE_INTERVAL = int(os.getenv('MODEL_UPDATE_INTERVAL', '3600'))  # 1 hour in seconds
    PREDICTION_DAYS_DEFAULT = int(os.getenv('PREDICTION_DAYS_DEFAULT', '30'))
    
    # API Rate Limiting
    COINGECKO_RATE_LIMIT = int(os.getenv('COINGECKO_RATE_LIMIT', '50'))  # requests per minute
    GLASSNODE_RATE_LIMIT = int(os.getenv('GLASSNODE_RATE_LIMIT', '100'))  # requests per minute
