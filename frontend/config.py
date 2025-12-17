"""
Configuration settings for the Streamlit frontend.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

# API Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# API Endpoints
ENDPOINTS = {
    "parties": f"{API_BASE_URL}/api/parties",
    "relationships": f"{API_BASE_URL}/api/relationships",
    "scoring": f"{API_BASE_URL}/api/scoring",
    "stats": f"{API_BASE_URL}/api/stats",
    "health": f"{API_BASE_URL}/health",
}

# Relationship type display names (for better readability)
RELATIONSHIP_LABELS = {
    "supplies_to": "Supplies To",
    "manufactures_for": "Manufactures For",
    "distributes_for": "Distributes To",
    "sells_to": "Sells To",
}

# Party type colors for visualization (professional palette)
PARTY_TYPE_COLORS = {
    "supplier": "#3498db",      # Blue
    "manufacturer": "#27ae60",  # Green
    "distributor": "#9b59b6",   # Purple
    "retailer": "#e74c3c",      # Red
    "customer": "#f39c12",      # Orange
    "individual": "#1abc9c",    # Teal
    "business": "#34495e",      # Dark Gray
}

# Score band colors
SCORE_BAND_COLORS = {
    "excellent": "#28a745",  # Green
    "good": "#5cb85c",       # Light Green
    "fair": "#f0ad4e",       # Orange
    "poor": "#d9534f",       # Red
}

# App settings
APP_TITLE = "KYCC - Supply Chain Credit Scoring"
APP_ICON = ""
