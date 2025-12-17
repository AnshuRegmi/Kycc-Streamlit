import sys
import os

# Add frontend directory to path
sys.path.append(os.path.join(os.getcwd(), 'frontend'))

print("\n--- Testing API Client ---")
try:
    from api_client import api_client
    
    # Test Party Details
    print("\nTesting get_party_with_credit_score(1)...")
    data = api_client.get_party_with_credit_score(1)
    print(f"Result keys: {list(data.keys())}")
    if "party" in data and "credit_score" in data:
        print("SUCCESS: Returned composite object with 'party' and 'credit_score'")
        print(f"Party Name: {data['party'].get('name')}")
        print(f"Credit Score: {data['credit_score'].get('score')}")
    else:
        print(f"FAILURE: Unexpected structure: {data}")

    # Test Network
    print("\nTesting get_party_network(1)...")
    net = api_client.get_party_network(1)
    if "error" in net:
        print(f"FAILURE: {net['error']}")
    else:
        print(f"Network Result keys: {list(net.keys())}")
        if "root_party" in net and "nodes" in net and "edges" in net:
            print("SUCCESS: Returned 'root_party', 'nodes', and 'edges'")
            print(f"Root Party: {net['root_party'].get('name')}")
            print(f"Nodes count: {len(net['nodes'])}")
            print(f"Edges count: {len(net['edges'])}")
        else:
            print(f"FAILURE: Missing keys. Got: {list(net.keys())}")

except Exception as e:
    print(f"Error testing API client: {e}")
    import traceback
    traceback.print_exc()
