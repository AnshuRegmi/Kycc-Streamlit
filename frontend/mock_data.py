"""
Mock data for the KYCC application when the backend is offline.
"""

import json
import os

def load_sample_data():
    """Load data from sampleData.json or fall back to defaults."""
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(current_dir, "sampleData.json")
        
        if os.path.exists(json_path):
            with open(json_path, 'r') as f:
                data = json.load(f)
                
            # Transform data to match expected API structure
            
            # 1. Parties
            parties = []
            credit_scores = {}
            
            # Check if 'parties' key exists or if the root is the list or dict
            raw_parties = data.get("parties", []) if isinstance(data, dict) else []
            
            for p in raw_parties:
                # Extract credit score if present
                if "credit_score" in p:
                    cs = p["credit_score"]
                    if isinstance(cs, dict):
                        # Store by party ID in complex format
                        credit_scores[str(p["id"])] = {
                            "party_id": p["id"],
                            "score": cs.get("final_score"),
                            "rating": cs.get("score_band"),
                            "factors": list(cs.get("components", {}).keys())
                        }
                    else:
                        # Simple integer score - Derive rating
                        score_val = int(cs)
                        if score_val >= 700:
                            rating = "Good"
                        elif score_val >= 600:
                            rating = "Fair"
                        else:
                            rating = "Poor"
                            
                        credit_scores[str(p["id"])] = {
                            "party_id": p["id"],
                            "score": score_val,
                            "rating": rating, 
                            "factors": [] 
                        }
                
                # Normalize party fields
                p["kyc_verified"] = 1 if p.get("kyc_verified") is True else (0 if p.get("kyc_verified") is False else p.get("kyc_verified"))
                parties.append(p)
                
            # 2. Relationships
            relationships = []
            
            # Extract from networkGraph dictionary
            network_graph = data.get("networkGraph", {})
            raw_edges = []
            
            if isinstance(network_graph, dict):
                 raw_edges = network_graph.get("edges", [])
            elif isinstance(network_graph, list):
                 raw_edges = network_graph

            # Also check upstreamNetworkGraph if networkGraph is empty
            if not raw_edges:
                upstream_graph = data.get("upstreamNetworkGraph", {})
                if isinstance(upstream_graph, dict):
                    raw_edges = upstream_graph.get("edges", [])

            # Fallback to direct relationships key
            if not raw_edges:
                 raw_edges = data.get("relationships", [])

            # Helper to normalize edge structure
            for i, edge in enumerate(raw_edges):
                if not isinstance(edge, dict):
                    continue
                    
                # Check for various common edge formats
                source = edge.get("from") or edge.get("source") or edge.get("source_party_id")
                target = edge.get("to") or edge.get("target") or edge.get("target_party_id")
                
                if source and target:
                    relationships.append({
                        "id": edge.get("id", 1000 + i),
                        "source_party_id": source,
                        "target_party_id": target,
                        "type": edge.get("type", "Connects"),
                        "status": "Active",
                        "start_date": "2024-01-01"
                    })
            
            # 3. Sample Network Graph fallback
            # Generate sample edges if no relationships exist
            if not relationships and len(parties) > 1:
                # Create a simple chain for demo: 0->1, 1->2, etc.
                for i in range(len(parties) - 1):
                    relationships.append({
                        "id": 100 + i,
                        "source_party_id": parties[i]["id"],
                        "target_party_id": parties[i+1]["id"],
                        "type": "Connects_To",
                        "status": "Active",
                        "start_date": "2024-01-01"
                    })

            # Create network nodes/edges for graph
            network = {
                "nodes": [{"id": p["id"], "label": p["name"], "group": p.get("party_type", "Unknown")} for p in parties],
                "edges": [{"from": r["source_party_id"], "to": r["target_party_id"]} for r in relationships]
            }

            return {
                "health": {"status": "ok", "mock_mode": True},
                "parties": parties,
                "relationships": relationships,
                "credit_scores": credit_scores,
                "transactions": data.get("transactions", []),
                "network": network
            }
            
    except Exception as e:
        print(f"Error loading sampleData.json: {e}")
        pass

    # Fallback Data
    return {
        "health": {
            "status": "ok",
            "version": "1.0.0",
            "mock_mode": True
        },
        "parties": [
            {
                "id": 1,
                "name": "Global Electronics Ltd",
                "type": "Manufacturer",
                "tax_id": "US-987654321",
                "kyc_verified": 1,
                "risk_score": 85,
                "status": "Active"
            },
            {
                "id": 2,
                "name": "Fast Logistics Inc",
                "type": "Logistics",
                "tax_id": "US-123456789",
                "kyc_verified": 1,
                "risk_score": 92,
                "status": "Active"
            }
        ],
        "relationships": [
             {
                "id": 101,
                "source_party_id": 1,
                "target_party_id": 2,
                "type": "Supplies To",
                "status": "Active",
                "start_date": "2023-01-15"
            }
        ],
        "credit_scores": {
            "1": {
                "party_id": 1,
                "score": 850,
                "rating": "A",
                "factors": ["Strong Financials"]
            }
        },
        "transactions": [],
        "network": {
            "nodes": [
                {"id": 1, "label": "Global Electronics", "group": "Manufacturer"},
                {"id": 2, "label": "Fast Logistics", "group": "Logistics"}
            ],
            "edges": [
                {"from": 1, "to": 2}
            ]
        }
    }

MOCK_DATA = load_sample_data()
