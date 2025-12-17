# KYCC Streamlit Frontend

A lightweight Streamlit-based frontend for the KYCC (Know Your Customer's Customer) supply chain credit scoring platform.

## 📁 Folder Structure

```
frontend/
├── app.py                  # Main Streamlit application entry point
├── api_client.py           # API client for backend communication
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── .env.example            # Example environment variables
└── pages/
    ├── __init__.py
    ├── parties.py          # Parties view and search page
    └── network_graph.py    # Network visualization page
```

## 🚀 Getting Started

### 1. Install Dependencies

```bash
cd frontend
pip install -r requirements.txt
```

### 2. Configure Backend URL (Optional)

Copy `.env.example` to `.env` and update if your backend runs on a different URL:

```bash
cp .env.example .env
# Edit .env if needed (default is http://localhost:8000)
```

### 3. Start the Backend

Make sure the KYCC backend is running (from the project root):

```bash
# Option 1: Using the run script
.\run_all.ps1

# Option 2: Manually
cd backend
python -m uvicorn main:app --port 8000 --reload
```

### 4. Run Streamlit Frontend

```bash
cd frontend
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📋 Features

### 🏠 Home Page
- Overview dashboard with quick stats
- Total parties, relationships, and party types count
- Quick navigation to other sections

### 👥 Parties Page
- **View All Parties**: Browse all parties with filtering by type
- **Search Party**: Search by name, ID, or tax ID
- **Party Details**: 
  - Basic information (name, type, KYC status)
  - Credit score with visual band indicator
  - Recent transactions list
  - Direct counterparties
  - Score history chart

### 🔗 Network Graph Page
- Select any party to visualize its network
- Choose network direction (upstream/downstream)
- Adjust network depth (1-10 levels)
- Interactive graph visualization (requires `streamlit-agraph`)
- Fallback text-based visualization
- Tables showing connected parties and relationships

## 🎨 Customization

### Colors

Party type and score band colors can be customized in `config.py`:

```python
PARTY_TYPE_COLORS = {
    "supplier": "#FF6B6B",
    "manufacturer": "#4ECDC4",
    # ...
}

SCORE_BAND_COLORS = {
    "excellent": "#28a745",
    "good": "#5cb85c",
    # ...
}
```

### Relationship Labels

Display names for relationship types:

```python
RELATIONSHIP_LABELS = {
    "supplies_to": "Supplies to",
    "manufactures_for": "Manufactures for",
    "distributes_for": "Distributes to",
    "sells_to": "Sells to",
}
```

## 🔧 Troubleshooting

### Backend Connection Issues

If you see "Backend Offline" in the sidebar:
1. Ensure the backend is running on port 8000
2. Check that CORS is configured in the backend (it should be by default)
3. Verify the `API_BASE_URL` in your `.env` file

### Graph Visualization Not Working

Install the optional visualization library:

```bash
pip install streamlit-agraph
```

### No Data Showing

1. Ensure you have seeded data in the database
2. Run the synthetic data ingestion script:
   ```bash
   cd backend
   python scripts/seed_synthetic_profiles.py
   ```

## 📝 API Endpoints Used

The frontend uses these backend endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Backend health check |
| `/api/parties` | GET | List all parties |
| `/api/parties/{id}` | GET | Get party by ID |
| `/api/parties/{id}/credit-score` | GET | Get party with credit score |
| `/api/parties/{id}/transactions` | GET | Get party transactions |
| `/api/parties/{id}/network` | GET | Get party network graph |
| `/api/parties/{id}/counterparties` | GET | Get direct counterparties |
| `/api/relationships` | GET | List all relationships |
| `/api/scoring/history/{id}` | GET | Get scoring history |

## 🤝 Contributing

When adding new pages:
1. Create a new file in `pages/` folder
2. Implement a `render_*_page()` function
3. Add the page to the sidebar navigation in `app.py`
4. Add any new API calls to `api_client.py`
