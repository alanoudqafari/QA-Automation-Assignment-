import requests
import json

def test_dummyjson_auth():
    print("Testing DummyJSON Auth API with correct credentials...")
    
    # Test with the correct credentials from documentation
    url = "https://dummyjson.com/auth/login"
    payload = {
        "username": "emilys",
        "password": "emilyspass",
        "expiresInMins": 30
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    print(f"Testing URL: {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        # First test without session to see basic response
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code == 200:
            data = response.json()
            token = data.get('accessToken')
            print(f"✓ Login successful! Token: {token[:30]}...")
            
            # Test protected endpoint
            headers_with_token = {
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
            
            me_response = requests.get("https://dummyjson.com/auth/me", headers=headers_with_token)
            print(f"Protected endpoint status: {me_response.status_code}")
            if me_response.status_code == 200:
                print(f"Protected response: {json.dumps(me_response.json(), indent=2)}")
            else:
                print(f"Protected error: {me_response.text}")
                
        else:
            print("✗ Login failed!")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_dummyjson_auth()