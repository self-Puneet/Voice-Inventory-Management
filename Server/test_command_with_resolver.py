"""
Test script for command API with medicine resolver
"""

import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:5000/api"

def test_command(text, expected_intent=None):
    """Test a command"""
    print(f"\n{'='*80}")
    print(f"Testing: '{text}'")
    print(f"{'='*80}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/command",
            json={"text": text},
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        print(json.dumps(response.json(), indent=2))
        
        if expected_intent:
            result = response.json()
            if 'intent' in result:
                actual_intent = result['intent']
                if actual_intent == expected_intent:
                    print(f"✓ Intent matched: {expected_intent}")
                else:
                    print(f"✗ Intent mismatch. Expected: {expected_intent}, Got: {actual_intent}")
        
        return response.json()
        
    except requests.exceptions.ConnectionError:
        print("✗ Error: Could not connect to the server. Is it running?")
        return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def main():
    """Run all tests"""
    print("Testing Command API with Medicine Resolver")
    print("=" * 80)
    
    # Test 1: Update inventory with full medicine name
    test_command(
        "add 50 tablets of Paracetamol 500mg",
        expected_intent="update_inventory"
    )
    
    # Test 2: Update inventory with partial medicine name
    test_command(
        "add 10 strips of paracetamol",
        expected_intent="update_inventory"
    )
    
    # Test 3: Get stock
    test_command(
        "what is the stock of paracetamol",
        expected_intent="get_stock"
    )
    
    # Test 4: Get expiration
    test_command(
        "when does paracetamol expire",
        expected_intent="know_expiration"
    )
    
    # Test 5: Another medicine
    test_command(
        "give me stock of aspirin",
        expected_intent="get_stock"
    )
    
    # Test 6: Fuzzy match test
    test_command(
        "add 20 tablets of ibuprofn",  # Misspelled
        expected_intent="update_inventory"
    )
    
    # Test 7: Invalid medicine
    test_command(
        "what is the stock of medicine that does not exist at all xyz123",
        expected_intent="get_stock"
    )
    
    print(f"\n{'='*80}")
    print("Testing complete!")
    print(f"{'='*80}")

if __name__ == "__main__":
    main()
