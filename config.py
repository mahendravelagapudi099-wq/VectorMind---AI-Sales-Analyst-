"""
VectorMind Configuration
Centralized configuration for the AI Sales Analyst system
"""

import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
REPORTS_DIR = BASE_DIR / "reports"
MODELS_DIR = BASE_DIR / "models"
CHROMA_DIR =    BASE_DIR / "chroma_db"

# Create directories if they don't exist
for directory in [DATA_DIR, REPORTS_DIR, MODELS_DIR, CHROMA_DIR]:
    directory.mkdir(exist_ok=True)

from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# LLM Configuration (Cohere)
LLM_CONFIG = {
    "provider": "cohere",  # Options: ollama, cohere
    "api_key": os.getenv("COHERE_API_KEY", "l4QEzAQKgx4HXqkisLzle0AFOFrIiCmpQIHHgXOu"),
    "model": "command-nightly",  # Latest experimental model
    "temperature": 0.3,
    "max_tokens": 2500,
}

# Legacy Ollama Config (kept for reference)
OLLAMA_CONFIG = {
    "base_url": "http://localhost:11434",
    "model": "phi3",
}

# RAG Configuration (ChromaDB)
RAG_CONFIG = {
    "collection_name": "sales_data",
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "chunk_size": 500,
    "chunk_overlap": 50,
    "top_k": 100,  # Max retrieval for full context
}

# Analytics Configuration
ANALYTICS_CONFIG = {
    "date_column": "date",
    "revenue_column": "revenue",
    "units_column": "units",
    "region_column": "region",
    "product_column": "product",
    "forecast_days": [7, 30],  # 7-day and 30-day forecasts
}

# Agent Configuration
AGENT_CONFIG = {
    "report_schedule": "weekly",  # Options: daily, weekly, monthly
    "alert_threshold": {
        "revenue_drop": 0.15,  # 15% drop triggers alert
        "anomaly_score": 0.8,  # Isolation Forest threshold
    },
}

# Dashboard Configuration
DASHBOARD_CONFIG = {
    "title": "VectorMind - AI Sales Analyst",
    "page_icon": "📊",
    "layout": "wide",
    "theme": "dark",
}

# Logging Configuration
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": BASE_DIR / "vectormind.log",
}
