"""
Network Graph Page - Visualize Party Relationships
Displays interactive network graphs showing relationships between parties.
"""
import streamlit as st
import pandas as pd
from typing import Dict, Any, List, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api_client import api_client
from config import PARTY_TYPE_COLORS, RELATIONSHIP_LABELS


def render_network_page():
    """Main function to render the network graph page."""
    st.title("Network Graph")
    st.markdown("<p style='opacity: 0.8;'>Visualize relationships between parties in your supply chain</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Party selection
    st.subheader("Select a Party")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        search_term = st.text_input(
            "Search party by name or ID",
            placeholder="Enter party name or ID...",
            key="network_search"
        )
    
    # Fetch all parties for dropdown
    parties = api_client.get_parties(limit=500)
    
    if not parties:
        st.error("No parties found. Please ensure the backend is running and has data.")
        return
    
    # Create party options
    party_options = {f"{p['name']} (ID: {p['id']})": p['id'] for p in parties}
    
    # Check if we have a party ID from session state (from parties page)
    default_index = 0
    if 'network_party_id' in st.session_state:
        target_id = st.session_state['network_party_id']
        for idx, (label, pid) in enumerate(party_options.items()):
            if pid == target_id:
                default_index = idx + 1  # +1 because of "-- Select --"
                break
    
    # Filter parties if search term provided
    if search_term:
        filtered = api_client.search_parties(search_term)
        if filtered:
            party_options = {f"{p['name']} (ID: {p['id']})": p['id'] for p in filtered}
            st.info(f"Found {len(filtered)} matching parties")
        else:
            st.warning("No parties match your search.")
    
    # Party dropdown
    selected_party_label = st.selectbox(
        "Select a party to visualize",
        options=["-- Select a party --"] + list(party_options.keys()),
        index=0
    )
    
    if selected_party_label == "-- Select a party --":
        st.info("Select a party above to visualize its relationship network.")
        
        # Show overall network stats
        render_network_overview()
        return
    
    # Get selected party ID
    party_id = party_options[selected_party_label]
    
    st.markdown("---")
    
    # Network visualization options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        direction = st.selectbox(
            "Network Direction",
            options=["downstream", "upstream"],
            format_func=lambda x: "Downstream (Who they sell to)" if x == "downstream" else "Upstream (Who supplies them)"
        )
    
    with col2:
        depth = st.slider("Network Depth", min_value=1, max_value=10, value=3)
    
    with col3:
        show_both = st.checkbox("Show Both Directions", value=False)
    
    # Fetch and display network
    render_party_network(party_id, direction, depth, show_both)


def render_network_overview():
    """Render an overview of the entire network."""
    st.subheader("Network Overview")
    
    # Get all relationships
    relationships = api_client.get_relationships(limit=500)
    
    if not relationships:
        st.info("No relationships in the database yet.")
        return
    
    # Stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Relationships", len(relationships))
    
    with col2:
        # Count unique parties involved
        parties_involved = set()
        for r in relationships:
            parties_involved.add(r.get("from_party_id"))
            parties_involved.add(r.get("to_party_id"))
        st.metric("Parties Connected", len(parties_involved))
    
    with col3:
        # Relationship type distribution
        rel_types = [r.get("relationship_type", "unknown") for r in relationships]
        unique_types = len(set(rel_types))
        st.metric("Relationship Types", unique_types)
    
    # Relationship type breakdown
    st.markdown("### Relationship Type Distribution")
    
    rel_type_counts = pd.Series(rel_types).value_counts()
    
    # Make labels more readable
    readable_labels = {k: RELATIONSHIP_LABELS.get(k, k.replace("_", " ").title()) for k in rel_type_counts.index}
    rel_type_counts.index = [readable_labels.get(k, k) for k in rel_type_counts.index]
    
    st.bar_chart(rel_type_counts)
    
    # Recent relationships table
    st.markdown("### Recent Relationships")
    
    df = pd.DataFrame(relationships[:20])
    
    if "established_date" in df.columns:
        df["established_date"] = pd.to_datetime(df["established_date"]).dt.strftime("%Y-%m-%d")
    
    if "relationship_type" in df.columns:
        df["relationship_type"] = df["relationship_type"].apply(
            lambda x: RELATIONSHIP_LABELS.get(x, x.replace("_", " ").title())
        )
    
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_party_network(party_id: int, direction: str, depth: int, show_both: bool):
    """Render the network graph for a specific party."""
    
    # Fetch network data
    with st.spinner(f"Loading {direction} network..."):
        network_data = api_client.get_party_network(party_id, direction, depth)
    
    if "error" in network_data:
        st.error(f"Error loading network: {network_data['error']}")
        return
    
    root_party = network_data.get("root_party", {})
    nodes = network_data.get("nodes", [])
    edges = network_data.get("edges", [])
    
    # Display root party info
    st.subheader(f"Network for: {root_party.get('name', 'Unknown')}")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Connected Parties", len(nodes))
    
    with col2:
        st.metric("Relationships", len(edges))
    
    with col3:
        st.metric("Direction", direction.title())
    
    # If we want both directions, fetch the other one too
    if show_both:
        other_direction = "upstream" if direction == "downstream" else "downstream"
        with st.spinner(f"Loading {other_direction} network..."):
            other_network = api_client.get_party_network(party_id, other_direction, depth)
        
        if "error" not in other_network:
            # Merge nodes and edges (avoiding duplicates)
            existing_node_ids = {n.get("id") for n in nodes}
            for node in other_network.get("nodes", []):
                if node.get("id") not in existing_node_ids:
                    nodes.append(node)
                    existing_node_ids.add(node.get("id"))
            
            existing_edge_ids = {e.get("id") for e in edges}
            for edge in other_network.get("edges", []):
                if edge.get("id") not in existing_edge_ids:
                    edges.append(edge)
    
    if not nodes and not edges:
        st.info("This party has no connections in the specified direction.")
        return
    
    st.markdown("---")
    
    # Visualize the network
    render_network_visualization(root_party, nodes, edges)
    
    # Show details tables
    st.markdown("---")
    
    tab1, tab2 = st.tabs(["Connected Parties", "Relationships"])
    
    with tab1:
        render_nodes_table(nodes)
    
    with tab2:
        render_edges_table(edges, nodes)


def render_network_visualization(root_party: Dict, nodes: List[Dict], edges: List[Dict]):
    """Render the network graph visualization using Streamlit Flow (React Flow wrapper)."""
    
    st.subheader("Network Visualization")
    
    try:
        from streamlit_flow import streamlit_flow
        from streamlit_flow.elements import StreamlitFlowNode, StreamlitFlowEdge
        from streamlit_flow.layouts import TreeLayout
        
        # Create Nodes
        flow_nodes = []
        
        # Root Node
        root_id = str(root_party.get("id"))
        root_name = root_party.get("name", f"Party {root_id}")
        
        flow_nodes.append(StreamlitFlowNode(
            id=root_id,
            pos=(0, 0),
            data={'content': f"ROOT: {root_name}"},
            type="default",
            style={
                'background': '#FFEEEE',
                'border': '2px solid #FF4444', 
                'color': '#333',
                'width': 200,
                'padding': '10px',
                'borderRadius': '5px',
                'fontWeight': 'bold'
            },
            source_position='bottom',
            target_position='top',
            draggable=True
        ))
        
        # Other Nodes
        for node in nodes:
            node_id = str(node.get("id"))
            if node_id == root_id:
                continue
            
            name = node.get("name", f"Party {node_id}")
            party_type = node.get("party_type", "Unknown").title()
            
            # Color based on type
            type_key = node.get("party_type", "").lower()
            border_color = PARTY_TYPE_COLORS.get(type_key, "#888888")
            
            flow_nodes.append(StreamlitFlowNode(
                id=node_id,
                pos=(0, 0),
                data={'content': f"{name}\n({party_type})"},
                type="default",
                style={
                    'background': '#FFFFFF',
                    'border': f'2px solid {border_color}',
                    'color': '#333',
                    'width': 180,
                    'padding': '10px',
                    'borderRadius': '5px'
                },
                source_position='bottom',
                target_position='top',
                draggable=True
            ))
            
        # Create Edges
        flow_edges = []
        for edge in edges:
            # Handle various key formats for source/target
            src = str(edge.get("from_party_id") or edge.get("source_party_id") or edge.get("source") or edge.get("from"))
            dst = str(edge.get("to_party_id") or edge.get("target_party_id") or edge.get("target") or edge.get("to"))
            
            if src == "None" or dst == "None":
                continue
                
            edge_id = f"e_{src}-{dst}"
            
            flow_edges.append(StreamlitFlowEdge(
                id=edge_id,
                source=src,
                target=dst,
                edge_type="smoothstep",
                animated=True,
                marker_end={"type": "arrowclosed"},
                style={
                    'stroke': '#555',
                    'strokeWidth': 2
                }
            ))
            
        # Create State
        from streamlit_flow.state import StreamlitFlowState
        state = StreamlitFlowState(flow_nodes, flow_edges)

        # Render Flow with Tree Layout
        streamlit_flow(
            state=state,
            layout=TreeLayout(direction='down'),
            fit_view=True,
            height=600,
            key=f"network_{root_id}"
        )
        
    except ImportError:
        st.error("`streamlit-flow-component` not found. Please install: `pip install streamlit-flow-component`")
        render_text_based_network(root_party, nodes, edges)
    except Exception as e:
        st.error(f"Error rendering React Flow: {e}")
        render_text_based_network(root_party, nodes, edges)


def render_text_based_network(root_party: Dict, nodes: List[Dict], edges: List[Dict]):
    """Render a text-based network visualization as fallback."""
    
    st.markdown("### Network Structure")
    
    root_name = root_party.get("name", "Unknown")
    root_id = root_party.get("id")
    
    st.markdown(f"**{root_name}** (Center Party)")
    
    # Group edges by relationship type
    relationships_by_type = {}
    
    for edge in edges:
        rel_type = edge.get("relationship_type", "unknown")
        readable_type = RELATIONSHIP_LABELS.get(rel_type, rel_type.replace("_", " ").title())
        
        if readable_type not in relationships_by_type:
            relationships_by_type[readable_type] = []
        
        # Find the connected party
        from_id = edge.get("from_party_id")
        to_id = edge.get("to_party_id")
        
        connected_id = to_id if from_id == root_id else from_id
        connected_party = next((n for n in nodes if n.get("id") == connected_id), None)
        
        if connected_party:
            direction = "->" if from_id == root_id else "<-"
            relationships_by_type[readable_type].append({
                "party": connected_party,
                "direction": direction
            })
    
    # Display grouped relationships
    for rel_type, connections in relationships_by_type.items():
        with st.expander(f"{rel_type} ({len(connections)} connections)", expanded=True):
            for conn in connections:
                party = conn["party"]
                direction = conn["direction"]
                party_type = party.get("party_type", "").title()
                
                color = PARTY_TYPE_COLORS.get(party.get("party_type", "").lower(), "#888888")
                
                st.markdown(f"""
                <div style="
                    display: flex;
                    align-items: center;
                    padding: 8px;
                    margin: 4px 0;
                    background-color: rgba(128, 128, 128, 0.1);
                    border-radius: 8px;
                    border-left: 4px solid {color};
                ">
                    <span style="font-size: 20px; margin-right: 10px;">{direction}</span>
                    <div>
                        <strong>{party.get('name', 'Unknown')}</strong>
                        <span style="opacity: 0.7; font-size: 12px;"> ({party_type})</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)


def render_nodes_table(nodes: List[Dict]):
    """Render the nodes as a table."""
    st.subheader("Connected Parties")
    
    if not nodes:
        st.info("No connected parties found.")
        return
    
    df = pd.DataFrame(nodes)
    
    # Select relevant columns
    display_cols = ["id", "name", "party_type"]
    available = [c for c in display_cols if c in df.columns]
    
    if available:
        df_display = df[available].copy()
        
        if "party_type" in df_display.columns:
            df_display["party_type"] = df_display["party_type"].apply(
                lambda x: x.title() if isinstance(x, str) else x
            )
        
        st.dataframe(df_display, use_container_width=True, hide_index=True)
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


def render_edges_table(edges: List[Dict], nodes: List[Dict]):
    """Render the relationships as a table."""
    st.subheader("Relationships")
    
    if not edges:
        st.info("No relationships found.")
        return
    
    # Create a mapping of node IDs to names
    node_map = {n.get("id"): n.get("name", f"Party {n.get('id')}") for n in nodes}
    
    # Build display data
    display_data = []
    for edge in edges:
        from_name = node_map.get(edge.get("from_party_id"), f"Party {edge.get('from_party_id')}")
        to_name = node_map.get(edge.get("to_party_id"), f"Party {edge.get('to_party_id')}")
        rel_type = edge.get("relationship_type", "unknown")
        readable_rel = RELATIONSHIP_LABELS.get(rel_type, rel_type.replace("_", " ").title())
        
        display_data.append({
            "From": from_name,
            "Relationship": readable_rel,
            "To": to_name,
            "Established": edge.get("established_date", "N/A")[:10] if edge.get("established_date") else "N/A"
        })
    
    df = pd.DataFrame(display_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    # Summary
    st.markdown("### Relationship Summary")
    
    rel_counts = df["Relationship"].value_counts()
    
    cols = st.columns(min(len(rel_counts), 4))
    
    for idx, (rel_type, count) in enumerate(rel_counts.items()):
        with cols[idx % 4]:
            st.metric(rel_type, count)


# Make this page directly runnable for testing
if __name__ == "__main__":
    render_network_page()
