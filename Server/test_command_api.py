"""
Test script for the /api/command endpoint
Tests the NLU integration with the Flask backend
"""

import requests
import json

# Configuration
FLASK_API_URL = "http://localhost:5000/api/command"
MODEL_INFO_URL = "http://localhost:5000/api/command/model-info"

# Test cases
test_cases = [
    "sold 2 tablets of Paracetamol",
    "add 50 strips of Dapagliflozin expiring on 2025-12-31",
    "check stock of Aspirin",
    "what medicines are expiring soon",
    "added 100 capsules of Vitamin D",
]

def test_model_info():
    """Test if the NLU model is loaded"""
    print("=" * 60)
    print("Testing Model Info Endpoint")
    print("=" * 60)
    
    try:
        response = requests.get(MODEL_INFO_URL)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        print()
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {str(e)}")
        print()
        return False

def test_command(text):
    """Test the command endpoint with given text"""
    print(f"\nTesting: '{text}'")
    print("-" * 60)
    
    try:
        payload = {"text": text}
        response = requests.post(FLASK_API_URL, json=payload)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\nIntent: {result['intent']['name']}")
            print(f"\nEntities:")
            for entity in result['entities']:
                print(f"  - {entity['entity']}: {entity['value']}")
        else:
            print(f"Error: {response.json()}")
        
        print()
        return response.status_code == 200
    
    except requests.exceptions.ConnectionError:
        print("Error: Cannot connect to Flask server. Make sure it's running on http://localhost:5000")
        return False
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def main():
    print("\n" + "=" * 60)
    print("NLU Command API Test Script")
    print("=" * 60)
    print()
    
    # Check model info first
    if not test_model_info():
        print("⚠️  Warning: Model info check failed. Proceeding with tests anyway...")
    
    # Run all test cases
    print("\n" + "=" * 60)
    print("Testing Command Endpoint")
    print("=" * 60)
    
    results = []
    for test_text in test_cases:
        success = test_command(test_text)
        results.append((test_text, success))
    
    # Summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    print(f"\nPassed: {passed}/{total}")
    
    for text, success in results:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status}: {text[:50]}...")
    
    print()

if __name__ == "__main__":
    main()
