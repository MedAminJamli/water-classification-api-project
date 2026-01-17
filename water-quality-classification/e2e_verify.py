
import urllib.request
import json
import time

def verify_end_to_end():
    print("--- End-to-End Verification ---")
    time.sleep(3) # Wait for server to start
    
    base_url = "http://localhost:8080/api"
    
    # 1. Test Client Login (Passwordless)
    try:
        login_data = json.dumps({"username": "client", "password": ""}).encode()
        req = urllib.request.Request(f"{base_url}/auth/login", data=login_data, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            token = data['token']
            print(f"✅ CLIENT LOGIN: SUCCESS. Token received.")
    except Exception as e:
        print(f"❌ CLIENT LOGIN: FAILED. {e}")
        return

    # 2. Test Get All Brands
    try:
        req = urllib.request.Request(f"{base_url}/v1/water-brands", headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            print(f"✅ GET ALL BRANDS: SUCCESS. Found {len(data)} brands.")
    except Exception as e:
        print(f"❌ GET ALL BRANDS: FAILED. {e}")

    # 3. Test Search Sidi Ali
    try:
        req = urllib.request.Request(f"{base_url}/v1/water-brands/Sidi%20Ali", headers={"Authorization": f"Bearer {token}"})
        with urllib.request.urlopen(req) as res:
            data = json.loads(res.read().decode())
            print(f"✅ GET SIDI ALI: SUCCESS. Brand: {data['brand_name']}")
    except Exception as e:
        print(f"❌ GET SIDI ALI: FAILED. {e}")

if __name__ == "__main__":
    verify_end_to_end()
