"""
API Client for connecting to the KYCC Backend.
This module handles all HTTP requests to the FastAPI backend.
"""
import requests
from typing import Optional, Dict, Any, List
from config import API_BASE_URL, ENDPOINTS


class APIClient:
    """Client for interacting with the KYCC Backend API."""
    
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url
        self.timeout = 30  # seconds
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Make an HTTP request to the backend.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint URL
            **kwargs: Additional arguments for requests
            
        Returns:
            JSON response data or error dict
        """
        try:
            # Try to connect to real backend first
            timeout = kwargs.pop('timeout', self.timeout)
            response = requests.request(
                method=method,
                url=endpoint,
                timeout=timeout,
                **kwargs
            )
            response.raise_for_status()
            
            # Handle empty responses (like DELETE)
            if response.status_code == 204:
                return {"success": True}
            
            return response.json()
            
        except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
            # Fallback to mock data if backend is unreachable
            print(f"Backend unreachable. Using mock data for {endpoint}")
            return self._get_mock_response(endpoint, kwargs.get("params", {}))
            
        except requests.exceptions.HTTPError as e:
            return {"error": f"HTTP Error: {e.response.status_code} - {e.response.text}"}
        except Exception as e:
            return {"error": f"Unexpected error: {str(e)}"}
    
    def _get_mock_response(self, endpoint: str, params: Dict) -> Any:
        """Generate mock response based on endpoint."""
        from mock_data import MOCK_DATA
        
        # Health check
        if "/health" in endpoint:
            return MOCK_DATA["health"]
            
        # Parties
        # Parties
        if "/parties" in endpoint and "/network" in endpoint:
            # Dynamic Network Generation
            try:
                party_id = int(endpoint.split("/")[-2])
                
                # Find root party
                root_party = next((p for p in MOCK_DATA["parties"] if p["id"] == party_id), None)
                if not root_party:
                    return {"error": "Party not found"}

                # Get all relationships for this party (simple depth-1 search for mock)
                # For a better tree, we could include depth-2, but let's start simple
                related_edges = []
                related_party_ids = {party_id}
                
                # First level connections
                for r in MOCK_DATA["relationships"]:
                    if r["source_party_id"] == party_id or r["target_party_id"] == party_id:
                        related_edges.append(r)
                        related_party_ids.add(r["source_party_id"])
                        related_party_ids.add(r["target_party_id"])
                
                # Filter nodes
                nodes = [p for p in MOCK_DATA["parties"] if p["id"] in related_party_ids]
                
                return {
                    "root_party": root_party,
                    "nodes": nodes,
                    "edges": related_edges
                }
            except (ValueError, IndexError):
                return {"error": "Invalid party ID"}

        elif "/parties" in endpoint and "/transactions" in endpoint:
            return MOCK_DATA["transactions"]
            
        elif "/parties" in endpoint and "/credit-score" in endpoint:
            try:
                party_id = int(endpoint.split("/")[-2])
                
                # Find party
                party = next((p for p in MOCK_DATA["parties"] if p["id"] == party_id), None)
                
                # Get score
                score = MOCK_DATA["credit_scores"].get(str(party_id), {})
                
                if party:
                    return {
                        "party": party,
                        "credit_score": score
                    }
                return {"error": "Party not found"}
            except (ValueError, IndexError):
                 return {"error": "Invalid party ID"}

        elif "/parties" in endpoint and not endpoint.endswith("/parties"):
            # Get single party
            try:
                party_id = int(endpoint.split("/")[-1])
                for p in MOCK_DATA["parties"]:
                    if p["id"] == party_id:
                        return p
                return {"error": "Party not found"}
            except ValueError:
                pass
                
        if "/parties" in endpoint:
            return MOCK_DATA["parties"]
            
        # Relationships
        if "/relationships" in endpoint:
            return MOCK_DATA["relationships"]
            
        # Scoring history
        if "/scoring/history" in endpoint:
            # Return dummy history
            return {
                "scores": [
                    {"computed_at": "2023-01-01T10:00:00", "score": 750},
                    {"computed_at": "2023-06-01T10:00:00", "score": 780},
                    {"computed_at": "2023-12-01T10:00:00", "score": 850}
                ]
            }
            
        return {"error": "Mock endpoint not implemented"}

    # =========================
    # HEALTH CHECK
    # =========================
    def check_health(self) -> Dict[str, Any]:
        """Check if the backend is running."""
        try:
             # Short timeout for health check to fail fast for mock mode
            return self._make_request("GET", f"{self.base_url}/health", timeout=1)
        except:
             return {"status": "ok", "mock_mode": True}
    
    # =========================
    # PARTIES
    # =========================
    def get_parties(self, skip: int = 0, limit: int = 100, party_type: Optional[str] = None) -> List[Dict]:
        """
        Get list of all parties.
        
        Args:
            skip: Number of records to skip (pagination)
            limit: Maximum number of records
            party_type: Filter by party type (optional)
        """
        params = {"skip": skip, "limit": limit}
        if party_type:
            params["party_type"] = party_type
            
        result = self._make_request("GET", ENDPOINTS["parties"], params=params)
        
        if isinstance(result, dict) and "error" in result:
            return []
        return result if isinstance(result, list) else []
    
    def get_party(self, party_id: int) -> Dict[str, Any]:
        """Get a specific party by ID."""
        return self._make_request("GET", f"{ENDPOINTS['parties']}/{party_id}")
    
    def search_parties(self, search_term: str, limit: int = 100) -> List[Dict]:
        """
        Search parties by name (client-side filtering).
        Since backend doesn't have search, we fetch all and filter.
        """
        all_parties = self.get_parties(limit=limit)
        if not all_parties:
            return []
        
        search_lower = search_term.lower()
        return [
            p for p in all_parties 
            if search_lower in p.get("name", "").lower() 
            or search_lower in str(p.get("id", ""))
            or search_lower in (p.get("tax_id") or "").lower()
            or search_lower in (p.get("external_id") or "").lower()
        ]
    
    def get_party_with_credit_score(self, party_id: int) -> Dict[str, Any]:
        """Get party details along with computed credit score."""
        return self._make_request("GET", f"{ENDPOINTS['parties']}/{party_id}/credit-score")
    
    def get_party_transactions(self, party_id: int, skip: int = 0, limit: int = 100) -> List[Dict]:
        """Get transactions for a specific party."""
        params = {"skip": skip, "limit": limit}
        result = self._make_request(
            "GET", 
            f"{ENDPOINTS['parties']}/{party_id}/transactions",
            params=params
        )
        if isinstance(result, dict) and "error" in result:
            return []
        return result if isinstance(result, list) else []
    
    def get_party_network(self, party_id: int, direction: str = "downstream", depth: int = 10) -> Dict[str, Any]:
        """
        Get network connections for a party.
        
        Args:
            party_id: The party ID
            direction: 'downstream' or 'upstream'
            depth: How many levels deep to traverse
        """
        params = {"direction": direction, "depth": depth}
        return self._make_request(
            "GET",
            f"{ENDPOINTS['parties']}/{party_id}/network",
            params=params
        )
    
    def get_party_counterparties(self, party_id: int) -> List[Dict]:
        """Get direct counterparties for a party."""
        result = self._make_request("GET", f"{ENDPOINTS['parties']}/{party_id}/counterparties")
        if isinstance(result, dict) and "error" in result:
            return []
        return result if isinstance(result, list) else []
    
    # =========================
    # RELATIONSHIPS
    # =========================
    def get_relationships(self, skip: int = 0, limit: int = 100) -> List[Dict]:
        """Get all relationships."""
        params = {"skip": skip, "limit": limit}
        result = self._make_request("GET", ENDPOINTS["relationships"], params=params)
        if isinstance(result, dict) and "error" in result:
            return []
        return result if isinstance(result, list) else []
    
    def get_relationship(self, relationship_id: int) -> Dict[str, Any]:
        """Get a specific relationship by ID."""
        return self._make_request("GET", f"{ENDPOINTS['relationships']}/{relationship_id}")
    
    # =========================
    # SCORING
    # =========================
    def get_score_history(self, party_id: int, limit: int = 10) -> Dict[str, Any]:
        """Get scoring history for a party."""
        params = {"limit": limit}
        return self._make_request(
            "GET",
            f"{ENDPOINTS['scoring']}/history/{party_id}",
            params=params
        )
    
    def run_scoring(self, party_id: str, **kwargs) -> Dict[str, Any]:
        """
        Run scoring for a party.
        
        Args:
            party_id: Party identifier
            **kwargs: Additional scoring parameters
        """
        params = {"party_id": party_id, **kwargs}
        return self._make_request("GET", f"{ENDPOINTS['scoring']}/run", params=params)


# Singleton instance for easy import
api_client = APIClient()
