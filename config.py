# Banking Agent Configuration File
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# MySQL Database Settings
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', ''),
    'database': os.getenv('DB_NAME', 'banking_db_v1'),
    'port': int(os.getenv('DB_PORT', 3306))
}

# Ollama Settings
OLLAMA_CONFIG = {
    'model': os.getenv('OLLAMA_MODEL', 'llama3.1'),
    'host': os.getenv('OLLAMA_HOST', 'http://localhost:11434')
}

# Flask Settings
FLASK_CONFIG = {
    'host': os.getenv('FLASK_HOST', '0.0.0.0'),
    'port': int(os.getenv('FLASK_PORT', 8084))
}

# Ollama Timeout Settings
OLLAMA_TIMEOUT = float(os.getenv('OLLAMA_TIMEOUT', 600.0))
