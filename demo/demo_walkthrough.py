"""
KYCC Demo Script - Complete Application Walkthrough
====================================================
This script demonstrates the full KYCC credit scoring pipeline.
Run this AFTER starting the backend server.

Usage:
    cd demo
    python demo_walkthrough.py
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_header(title):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def print_step(step_num, title):
    """Print a step header."""
    print(f"\n[Step {step_num}] {title}")
    print("-" * 50)

def print_json(data, indent=2):
    """Pretty print JSON data."""
    print(json.dumps(data, indent=indent, default=str))

def main():
    print_header("KYCC Credit Scoring Platform - Complete Demo")
    print(f"Base URL: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # =========================================================================
    # Step 1: Health Check
    # =========================================================================
    print_step(1, "Health Check - Is the API Running?")
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API is running!")
            print(f"   Status: {data['status']}")
            print(f"   Version: {data['version']}")
            print(f"   API Docs: {BASE_URL}/docs")
        else:
            print(f"❌ API returned status {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API!")
        print("   Please start the backend:")
        print("   cd backend && uvicorn main:app --reload --port 8000")
        return

    # =========================================================================
    # Step 2: View System Statistics
    # =========================================================================
    print_step(2, "System Statistics - Current State")
    response = requests.get(f"{BASE_URL}/api/stats")
    stats = response.json()
    print(f"📊 Current Database State:")
    print(f"   Total Parties: {stats['total_parties']}")
    print(f"   Total Relationships: {stats['total_relationships']}")
    print(f"   Scores Computed: {stats['credit_scoring']['total_scores_computed']}")

    # =========================================================================
    # Step 3: List Existing Parties
    # =========================================================================
    print_step(3, "List Parties (Supply Chain Companies)")
    response = requests.get(f"{BASE_URL}/api/parties?limit=5")
    parties = response.json()
    print(f"📋 Found {len(parties)} parties (showing first 5):")
    for p in parties[:5]:
        print(f"   - ID {p['id']}: {p['name']} ({p['party_type']})")

    # =========================================================================
    # Step 4: Create a New Party (if you want to test)
    # =========================================================================
    print_step(4, "Create a New Party (Demo)")
    
    demo_party = {
        "name": f"Demo Company {datetime.now().strftime('%H%M%S')}",
        "party_type": "manufacturer",
        "tax_id": f"TAX-DEMO-{datetime.now().strftime('%H%M%S')}",
        "kyc_verified": 1,
        "external_id": f"EXT-DEMO-{datetime.now().strftime('%H%M%S')}"
    }
    
    response = requests.post(f"{BASE_URL}/api/parties", json=demo_party)
    if response.status_code == 201:
        new_party = response.json()
        print(f"✅ Created new party:")
        print(f"   ID: {new_party['id']}")
        print(f"   Name: {new_party['name']}")
        print(f"   Type: {new_party['party_type']}")
        created_party_id = new_party['id']
    else:
        print(f"⚠️  Party creation returned: {response.status_code}")
        created_party_id = parties[0]['id'] if parties else 1

    # =========================================================================
    # Step 5: View Relationships
    # =========================================================================
    print_step(5, "Supply Chain Relationships")
    response = requests.get(f"{BASE_URL}/api/relationships?limit=5")
    relationships = response.json()
    print(f"🔗 Found {len(relationships)} relationships (showing first 5):")
    for r in relationships[:5]:
        print(f"   - Party {r['from_party_id']} --[{r['relationship_type']}]--> Party {r['to_party_id']}")

    # =========================================================================
    # Step 6: RUN CREDIT SCORING (Main Feature!)
    # =========================================================================
    print_step(6, "🎯 CREDIT SCORING - The Main Feature!")
    
    # Score a synthetic party
    scoring_params = {
        "party_id": "P-00001",
        "source_type": "synthetic",
        "name": "National Wholesale Ltd",
        "accounts": 3,
        "transactions_per_account": 10,
        "start_days_ago": 90,
        "currency": "USD",
        "persist": True
    }
    
    print(f"\n📝 Scoring Request:")
    print(f"   Party ID: {scoring_params['party_id']}")
    print(f"   Company: {scoring_params['name']}")
    print(f"   Accounts: {scoring_params['accounts']}")
    print(f"   Transactions: {scoring_params['transactions_per_account']} per account")
    
    response = requests.get(f"{BASE_URL}/api/scoring/run", params=scoring_params)
    
    if response.status_code == 200:
        score_result = response.json()
        
        # Color coding for terminal (works in most terminals)
        band = score_result.get('band', 'unknown')
        total_score = score_result.get('total_score', 0)
        
        print(f"\n🎯 CREDIT SCORE RESULT:")
        print(f"   ┌─────────────────────────────────────┐")
        print(f"   │  Score: {total_score:>6}  ({band.upper():^10})  │")
        print(f"   │  Decision: {score_result.get('decision', 'N/A'):^25}  │")
        print(f"   │  Confidence: {score_result.get('confidence', 0)*100:.1f}%                 │")
        print(f"   └─────────────────────────────────────┘")
        
        # Show components if available
        if 'components' in score_result:
            print(f"\n   Score Components:")
            for key, value in score_result['components'].items():
                print(f"      - {key}: {value}")
        
        # Show extracted features
        if 'features' in score_result:
            print(f"\n   Extracted Features:")
            for key, value in list(score_result['features'].items())[:6]:
                print(f"      - {key}: {value}")
    else:
        print(f"❌ Scoring failed: {response.status_code}")
        print(response.text)

    # =========================================================================
    # Step 7: Score Multiple Parties
    # =========================================================================
    print_step(7, "Batch Scoring - Multiple Parties")
    
    test_parties = [
        ("P-00005", "Continental Supply Chain Co"),
        ("P-00010", "Pacific Materials Corp"),
        ("P-00015", "Metro Distribution Hub"),
    ]
    
    print(f"📊 Scoring {len(test_parties)} parties:\n")
    
    for party_id, name in test_parties:
        params = {
            "party_id": party_id,
            "name": name,
            "accounts": 2,
            "transactions_per_account": 8,
            "start_days_ago": 60,
            "persist": True
        }
        response = requests.get(f"{BASE_URL}/api/scoring/run", params=params)
        if response.status_code == 200:
            result = response.json()
            band_emoji = {
                "excellent": "🌟",
                "good": "✅",
                "fair": "⚠️",
                "poor": "❌"
            }.get(result.get('band', ''), "❓")
            print(f"   {band_emoji} {name}: Score {result.get('total_score', 'N/A')} ({result.get('band', 'N/A')})")
        else:
            print(f"   ❌ {name}: Scoring failed")

    # =========================================================================
    # Step 8: View Party Network
    # =========================================================================
    print_step(8, "Supply Chain Network Graph")
    
    if parties:
        party_id = parties[0]['id']
        response = requests.get(f"{BASE_URL}/api/parties/{party_id}/network", 
                               params={"direction": "downstream", "depth": 5})
        if response.status_code == 200:
            network = response.json()
            nodes = network.get('nodes', [])
            edges = network.get('edges', [])
            print(f"🕸️  Network for Party {party_id}:")
            print(f"   Nodes (companies): {len(nodes)}")
            print(f"   Edges (connections): {len(edges)}")
            
            if nodes:
                print(f"\n   Network Members:")
                for node in nodes[:5]:
                    print(f"      - {node.get('name', 'Unknown')} ({node.get('party_type', 'N/A')})")

    # =========================================================================
    # Step 9: View Scoring History & Audit
    # =========================================================================
    print_step(9, "Scoring History & Audit Trail")
    
    # Audit log
    response = requests.get(f"{BASE_URL}/api/scoring/audit?limit=5")
    if response.status_code == 200:
        audit = response.json()
        print(f"📜 Recent Audit Log ({audit.get('count', 0)} entries):")
        for log in audit.get('logs', [])[:3]:
            print(f"   - Party {log['party_id']}: {log['action']} at {log['timestamp']}")

    # =========================================================================
    # Step 10: View Scorecard Configuration
    # =========================================================================
    print_step(10, "Active Scorecard Model")
    
    response = requests.get(f"{BASE_URL}/api/scoring/active")
    if response.status_code == 200:
        scorecard = response.json()
        print(f"⚙️  Active Scorecard:")
        print(f"   Version: {scorecard.get('version', 'N/A')}")
        print(f"   Source: {scorecard.get('source', 'N/A')}")
        print(f"   Base Score: {scorecard.get('base_score', 'N/A')}")
        
        weights = scorecard.get('weights', {})
        if weights:
            print(f"\n   Feature Weights (how each feature affects the score):")
            for name, weight in list(weights.items())[:5]:
                print(f"      - {name}: {weight}")

    # =========================================================================
    # Final Summary
    # =========================================================================
    print_header("Demo Complete! 🎉")
    
    # Get final stats
    response = requests.get(f"{BASE_URL}/api/stats")
    final_stats = response.json()
    
    print(f"""
📊 Final System State:
   - Total Parties: {final_stats['total_parties']}
   - Total Relationships: {final_stats['total_relationships']}
   - Credit Scores Computed: {final_stats['credit_scoring']['total_scores_computed']}
   - Average Score: {final_stats['credit_scoring'].get('average_credit_score', 'N/A')}

🔗 Useful Links:
   - API Documentation: {BASE_URL}/docs
   - Health Check: {BASE_URL}/health
   - All Parties: {BASE_URL}/api/parties
   - System Stats: {BASE_URL}/api/stats

🎯 Score Bands (300-900 range):
   - Excellent (750+): Low risk, approve with best terms
   - Good (650-749): Acceptable risk, standard terms
   - Fair (550-649): Moderate risk, consider additional checks
   - Poor (<550): High risk, requires manual review

💡 Try These:
   - Score a party: {BASE_URL}/api/scoring/run?party_id=P-00001
   - View network: {BASE_URL}/api/parties/1/network
   - Get history: {BASE_URL}/api/scoring/history/1
""")


if __name__ == "__main__":
    main()
