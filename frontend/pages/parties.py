"""
Parties Page - View and Search Parties
Displays all parties from the database with search functionality.
"""
import streamlit as st
import pandas as pd
from typing import Dict, Any, List, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api_client import api_client
from config import PARTY_TYPE_COLORS, SCORE_BAND_COLORS


def render_parties_page():
    """Main function to render the parties page."""
    st.title("Parties")
    st.markdown("<p style='opacity: 0.8;'>View and search all parties in your supply chain network</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Create tabs for different views
    tab1, tab2 = st.tabs(["All Parties", "Search Party"])
    
    with tab1:
        render_all_parties_view()
    
    with tab2:
        render_search_party_view()


def render_all_parties_view():
    """Render the view for all parties."""
    st.subheader("All Parties")
    
    # Filters in columns
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        party_type_filter = st.selectbox(
            "Filter by Party Type",
            options=["All", "supplier", "manufacturer", "distributor", "retailer", "customer", "individual", "business"],
            index=0
        )
    
    with col2:
        limit = st.slider("Number of parties to show", min_value=10, max_value=500, value=100, step=10)
    
    with col3:
        refresh_btn = st.button("Refresh", key="refresh_all")
    
    # Fetch parties
    with st.spinner("Loading parties..."):
        filter_type = None if party_type_filter == "All" else party_type_filter
        parties = api_client.get_parties(limit=limit, party_type=filter_type)
    
    if not parties:
        st.warning("No parties found. The database might be empty or the backend is not running.")
        return
    
    # Display stats
    st.markdown(f"**Found {len(parties)} parties**")
    
    # Convert to DataFrame for better display
    df = pd.DataFrame(parties)
    
    # Select and reorder columns
    display_columns = ["id", "name", "party_type", "tax_id", "kyc_verified", "email", "phone", "created_at"]
    available_columns = [col for col in display_columns if col in df.columns]
    df_display = df[available_columns].copy()
    
    # Format KYC verified column
    if "kyc_verified" in df_display.columns:
        df_display["kyc_verified"] = df_display["kyc_verified"].apply(lambda x: "Yes" if x == 1 else "No")
    
    # Format created_at
    if "created_at" in df_display.columns:
        df_display["created_at"] = pd.to_datetime(df_display["created_at"]).dt.strftime("%Y-%m-%d %H:%M")
    
    # Display as interactive dataframe
    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "id": st.column_config.NumberColumn("ID", width="small"),
            "name": st.column_config.TextColumn("Name", width="medium"),
            "party_type": st.column_config.TextColumn("Type", width="small"),
            "tax_id": st.column_config.TextColumn("Tax ID", width="medium"),
            "kyc_verified": st.column_config.TextColumn("KYC", width="small"),
            "email": st.column_config.TextColumn("Email", width="medium"),
            "phone": st.column_config.TextColumn("Phone", width="medium"),
            "created_at": st.column_config.TextColumn("Created", width="medium"),
        }
    )
    
    # Party type distribution chart
    st.markdown("---")
    st.subheader("Party Type Distribution")
    
    if "party_type" in df.columns:
        type_counts = df["party_type"].value_counts()
        st.bar_chart(type_counts)


def render_search_party_view():
    """Render the search and detail view for a specific party."""
    st.subheader("Search Party")
    
    # Search input
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_term = st.text_input(
            "Search by name, ID, or tax ID",
            placeholder="Enter party name, ID, or tax ID...",
            key="party_search"
        )
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        search_btn = st.button("Search", key="search_btn")
    
    # Alternative: Select from dropdown
    st.markdown("**Or select from list:**")
    
    parties = api_client.get_parties(limit=500)
    if parties:
        party_options = {f"{p['name']} (ID: {p['id']})": p['id'] for p in parties}
        selected_party = st.selectbox(
            "Select a party",
            options=["-- Select --"] + list(party_options.keys()),
            key="party_dropdown"
        )
        
        # Determine which party to show
        party_id_to_show = None
        
        if search_term and (search_btn or search_term):
            # Search for parties
            search_results = api_client.search_parties(search_term)
            
            if search_results:
                st.success(f"Found {len(search_results)} matching parties")
                
                # Show search results as cards
                for party in search_results[:10]:  # Limit to 10 results
                    with st.expander(f"{party.get('name', 'Unknown')} (ID: {party.get('id', '?')}) - {party.get('party_type', 'Unknown')}"):
                        if st.button(f"View Details", key=f"view_{party['id']}"):
                            party_id_to_show = party['id']
                            st.session_state['selected_party_id'] = party['id']
            else:
                st.warning("No parties found matching your search.")
        
        elif selected_party != "-- Select --":
            party_id_to_show = party_options[selected_party]
            st.session_state['selected_party_id'] = party_id_to_show
        
        # Check session state for selected party
        if 'selected_party_id' in st.session_state:
            party_id_to_show = st.session_state['selected_party_id']
        
        # Show party details if one is selected
        if party_id_to_show:
            st.markdown("---")
            render_party_details(party_id_to_show)
    else:
        st.warning("No parties available. Please check the backend connection.")


def render_party_details(party_id: int):
    """Render detailed view of a specific party including credit score."""
    st.subheader(f"Party Details (ID: {party_id})")
    
    # Fetch party with credit score
    with st.spinner("Loading party details..."):
        party_data = api_client.get_party_with_credit_score(party_id)
    
    if "error" in party_data:
        st.error(f"Error loading party: {party_data['error']}")
        return
    
    party = party_data.get("party", {})
    credit_score = party_data.get("credit_score")
    
    # Party Information Card
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### Basic Information")
        
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.markdown(f"**Name:** {party.get('name', 'N/A')}")
            st.markdown(f"**ID:** {party.get('id', 'N/A')}")
            st.markdown(f"**Party Type:** {party.get('party_type', 'N/A').title()}")
            st.markdown(f"**Tax ID:** {party.get('tax_id', 'N/A')}")
        
        with info_col2:
            kyc_status = "Verified" if party.get('kyc_verified', 0) == 1 else "Not Verified"
            st.markdown(f"**KYC Status:** {kyc_status}")
    
    with col2:
        # Credit Score Card
        st.markdown("### Credit Score")
        
        if credit_score:
            score = credit_score.get("final_score") or credit_score.get("score", 0)
            band = credit_score.get("score_band") or credit_score.get("band", "unknown")
            
            # Determine color based on band
            band_lower = band.lower() if band else "unknown"
            color = SCORE_BAND_COLORS.get(band_lower, "#666666")
            
            st.markdown(f"""
            <div style="
                background-color: {color}20;
                border: 2px solid {color};
                border-radius: 10px;
                padding: 20px;
                text-align: center;
            ">
                <h1 style="color: {color}; margin: 0;">{score}</h1>
                <p style="color: {color}; margin: 5px 0; font-weight: bold;">{band.upper()}</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Additional score details
            if "confidence" in credit_score:
                st.metric("Confidence", f"{credit_score['confidence']:.1%}")
            if "decision" in credit_score:
                st.metric("Decision", credit_score['decision'].title())
        else:
            st.info("No credit score available for this party.")
    
    # Transactions Section
    st.markdown("---")
    st.markdown("### Recent Transactions")
    
    with st.spinner("Loading transactions..."):
        transactions = api_client.get_party_transactions(party_id, limit=50)
    
    if transactions:
        df_txn = pd.DataFrame(transactions)
        
        # Format columns
        if "transaction_date" in df_txn.columns:
            df_txn["transaction_date"] = pd.to_datetime(df_txn["transaction_date"]).dt.strftime("%Y-%m-%d %H:%M")
        
        if "amount" in df_txn.columns:
            df_txn["amount"] = df_txn["amount"].apply(lambda x: f"${x:,.2f}")
        
        display_cols = ["id", "transaction_date", "amount", "transaction_type", "reference"]
        available = [c for c in display_cols if c in df_txn.columns]
        
        st.dataframe(df_txn[available], use_container_width=True, hide_index=True)
        
        st.caption(f"Showing {len(transactions)} most recent transactions")
    else:
        st.info("No transactions found for this party.")
    
    # Counterparties Section
    st.markdown("---")
    st.markdown("### Direct Counterparties")
    
    with st.spinner("Loading counterparties..."):
        counterparties = api_client.get_party_counterparties(party_id)
    
    if counterparties:
        cp_cols = st.columns(min(len(counterparties), 4))
        
        for idx, cp in enumerate(counterparties[:8]):  # Show max 8
            col_idx = idx % 4
            with cp_cols[col_idx]:
                st.markdown(f"""
                <div style="
                    background-color: rgba(128, 128, 128, 0.1);
                    border-radius: 8px;
                    padding: 10px;
                    margin-bottom: 10px;
                ">
                    <strong>{cp.get('name', 'Unknown')}</strong><br>
                    <small>{cp.get('party_type', '').title()}</small>
                </div>
                """, unsafe_allow_html=True)
        
        if len(counterparties) > 8:
            st.caption(f"...and {len(counterparties) - 8} more counterparties")
    else:
        st.info("No direct counterparties found.")
    
    # Score History Section
    st.markdown("---")
    st.markdown("### Score History")
    
    with st.spinner("Loading score history..."):
        history = api_client.get_score_history(party_id, limit=10)
    
    if history and "scores" in history and history["scores"]:
        scores = history["scores"]
        
        # Create a simple line chart of scores over time
        history_df = pd.DataFrame(scores)
        
        if "computed_at" in history_df.columns and "score" in history_df.columns:
            history_df["computed_at"] = pd.to_datetime(history_df["computed_at"])
            history_df = history_df.sort_values("computed_at")
            
            st.line_chart(history_df.set_index("computed_at")["score"])
        
        # Show table
        st.dataframe(history_df, use_container_width=True, hide_index=True)
    else:
        st.info("No score history available for this party.")
    
    # Button to view network
    st.markdown("---")
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("View Network Graph for this Party", use_container_width=True):
            st.session_state['network_party_id'] = party_id
            st.info("Navigate to 'Network Graph' page from the sidebar to see the relationship network.")


# Make this page directly runnable for testing
if __name__ == "__main__":
    render_parties_page()
