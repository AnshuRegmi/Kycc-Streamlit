import sys
import os
import json

# Add frontend directory to path
sys.path.append(os.path.join(os.getcwd(), 'frontend'))

print(f"Current Working Directory: {os.getcwd()}")
print(f"Checking for sampleData.json in: {os.path.join(os.getcwd(), 'frontend', 'sampleData.json')}")

if os.path.exists(os.path.join(os.getcwd(), 'frontend', 'sampleData.json')):
    print("sampleData.json FOUND")
    try:
        with open(os.path.join(os.getcwd(), 'frontend', 'sampleData.json'), 'r') as f:
            content = json.load(f)
            print("Successfully loaded JSON content.")
            print(f"Keys: {list(content.keys())}")
            if 'parties' in content:
                print(f"Parties count: {len(content['parties'])}")
                print(f"First party: {content['parties'][0]}")
    except Exception as e:
        print(f"Error reading JSON: {e}")

    if 'networkGraph' in content:
        print(f"networkGraph type: {type(content['networkGraph'])}")
        if isinstance(content['networkGraph'], list) and len(content['networkGraph']) > 0:
            print(f"First element in networkGraph: {content['networkGraph'][0]} (Type: {type(content['networkGraph'][0])})")
        elif isinstance(content['networkGraph'], dict):
             print(f"networkGraph keys: {list(content['networkGraph'].keys())}")
    else:
        print("networkGraph key NOT found")
else:
    print("sampleData.json NOT FOUND")

print("\n--- Testing mock_data.py ---")
try:
    from mock_data import MOCK_DATA
    print(f"Mock Data Keys: {list(MOCK_DATA.keys())}")
    print(f"Parties loaded in MOCK_DATA: {len(MOCK_DATA.get('parties', []))}")
    if len(MOCK_DATA.get('parties', [])) > 0:
        print(f"First Party Name: {MOCK_DATA['parties'][0].get('name')}")
        if MOCK_DATA['parties'][0].get('name') == "Global Electronics Ltd": # This is the fallback data
            print("WARNING: It seems to be using FALLBACK data, not sampleData.json")
    else:
        print("No parties in MOCK_DATA")
except Exception as e:
    print(f"Error importing mock_data: {e}")
