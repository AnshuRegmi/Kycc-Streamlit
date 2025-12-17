"""
KYCC - Know Your Customer's Customer
Main Streamlit Application

This is the entry point for the Streamlit frontend.
Run with: streamlit run app.py
"""
import streamlit as st
from config import APP_TITLE, APP_ICON


# =========================
# PAGE CONFIGURATION
# =========================
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)


# =========================
# CUSTOM STYLING
# =========================
st.markdown("""
<style>
    /* Main container padding */
    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        border-right: 1px solid rgba(49, 51, 63, 0.2);
    }
    
    /* Headers */
    h1, h2, h3 {
        font-family: 'Source Sans Pro', sans-serif;
        font-weight: 600;
        letter-spacing: -0.5px;
    }
    
    /* Metric cards */
    [data-testid="stMetricValue"] {
        font-size: 2rem;
        font-weight: 600;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        opacity: 0.8;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.2s;
    }
    
    /* Tables */
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
    }
    
    /* Info boxes */
    .stAlert {
        border-radius: 4px;
    }
    
    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 8px 16px;
        border-radius: 4px 4px 0 0;
    }
</style>
""", unsafe_allow_html=True)


# =========================
# SIDEBAR NAVIGATION
# =========================
def render_sidebar():
    """Render the sidebar with navigation options."""
    with st.sidebar:
        st.markdown("""
        <div style="padding: 1rem 0; text-align: center;">
            <h1 style="color: #3498db; margin: 0; font-size: 1.8rem;">KYCC</h1>
            <p style="opacity: 0.7; margin: 0; font-size: 0.8rem;">Supply Chain Credit Scoring</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Navigation menu
        st.markdown("<p style='opacity: 0.6; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px;'>Navigation</p>", unsafe_allow_html=True)
        
        page = st.radio(
            "Select Page",
            options=["Dashboard", "Parties", "Network Graph"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Backend status indicator
        st.markdown("<p style='opacity: 0.6; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1px;'>System Status</p>", unsafe_allow_html=True)
        check_backend_status()
        
        st.markdown("---")
        st.markdown("<p style='opacity: 0.5; font-size: 0.7rem;'>KYCC v1.0.0</p>", unsafe_allow_html=True)
        
    return page


def check_backend_status():
    """Check and display backend connection status."""
    from api_client import api_client
    
    result = api_client.check_health()
    
    if "mock_mode" in result and result["mock_mode"]:
         st.markdown("""
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 10px; height: 10px; background: #f1c40f; border-radius: 50%; display: inline-block;"></span>
            <span style="color: #f1c40f; font-size: 0.85rem;">Mock Mode</span>
        </div>
        <div style="font-size: 0.7rem; opacity: 0.7; margin-top: 4px;">Backend offline, using sample data.</div>
        """, unsafe_allow_html=True)
    elif "error" in result:
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 10px; height: 10px; background: #e74c3c; border-radius: 50%; display: inline-block;"></span>
            <span style="color: #e74c3c; font-size: 0.85rem;">Backend Offline</span>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="width: 10px; height: 10px; background: #27ae60; border-radius: 50%; display: inline-block;"></span>
            <span style="color: #27ae60; font-size: 0.85rem;">Backend Online</span>
        </div>
        """, unsafe_allow_html=True)


# =========================
# PAGE IMPORTS
# =========================
def show_home_page():
    """Display the home/dashboard page."""
    st.title("Dashboard")
    st.markdown("<p style='opacity: 0.8;'>Overview of your supply chain credit scoring platform</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick stats
    from api_client import api_client
    
    col1, col2, col3, col4 = st.columns(4)
    
    parties = api_client.get_parties(limit=1000)
    relationships = api_client.get_relationships(limit=1000)
    
    with col1:
        st.metric("Total Parties", len(parties) if parties else 0)
    
    with col2:
        st.metric("Relationships", len(relationships) if relationships else 0)
    
    with col3:
        if parties:
            unique_types = len(set(p.get("party_type", "") for p in parties))
            st.metric("Party Types", unique_types)
        else:
            st.metric("Party Types", 0)
    
    with col4:
        if parties:
            verified = sum(1 for p in parties if p.get("kyc_verified", 0) == 1)
            st.metric("KYC Verified", verified)
        else:
            st.metric("KYC Verified", 0)
    
    st.markdown("---")
    
    # Quick navigation cards
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
            padding: 1.5rem;
            border-radius: 8px;
            color: white;
            height: 100%;
        ">
            <h3 style="color: white; margin: 0 0 0.5rem 0;">Parties</h3>
            <p style="color: rgba(255,255,255,0.9); margin: 0; font-size: 0.9rem;">Browse and search all parties in your supply chain database.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #9b59b6 0%, #8e44ad 100%);
            padding: 1.5rem;
            border-radius: 8px;
            color: white;
            height: 100%;
        ">
            <h3 style="color: white; margin: 0 0 0.5rem 0;">Network Graph</h3>
            <p style="color: rgba(255,255,255,0.9); margin: 0; font-size: 0.9rem;">Visualize relationships and connections between parties.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Platform features
    st.subheader("Platform Features")
    
    features = [
        ("Party Analysis", "View and search all parties in your supply chain"),
        ("Network Visualization", "See relationship graphs between parties"),
        ("Credit Scoring", "Get scores based on KYC, transactions, and network data"),
        ("Score History", "Monitor scoring history and trends over time"),
    ]
    
    cols = st.columns(4)
    for idx, (title, desc) in enumerate(features):
        with cols[idx]:
            st.markdown(f"""
            <div style="padding: 1rem; border: 1px solid rgba(128, 128, 128, 0.2); border-radius: 6px; height: 100%;">
                <h4 style="margin: 0 0 0.5rem 0; font-size: 0.95rem;">{title}</h4>
                <p style="opacity: 0.8; margin: 0; font-size: 0.8rem;">{desc}</p>
            </div>
            """, unsafe_allow_html=True)


def show_parties_page():
    """Display the parties management page."""
    from pages.parties import render_parties_page
    render_parties_page()


def show_network_page():
    """Display the network graph page."""
    from pages.network_graph import render_network_page
    render_network_page()


# =========================
# MAIN APPLICATION
# =========================
def main():
    """Main application entry point."""
    # Render sidebar and get selected page
    selected_page = render_sidebar()
    
    # Route to the appropriate page
    if selected_page == "Dashboard":
        show_home_page()
    elif selected_page == "Parties":
        show_parties_page()
    elif selected_page == "Network Graph":
        show_network_page()


if __name__ == "__main__":
    main()
