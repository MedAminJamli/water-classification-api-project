import json
import urllib.request
import urllib.parse
from pathlib import Path

BASE_URL = "http://localhost:8080/api"
CSV_PATH = Path(r"c:\Users\mamou\API2025W\Project\myProject\water-quality-classification\data\processed\cleaned_data.csv")

def test_expert_add_brand():
    try:
        # 1. Login as expert (FIXED URL)
        print("Logging in as expert...")
        data = json.dumps({"username": "expert", "password": "expert123"}).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/auth/login", data=data, headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(req) as f:
            res_data = json.loads(f.read().decode('utf-8'))
            token = res_data['token']
            print("✅ Login successful.")
        
        # 2. Add brand
        print("Adding test brand 'Oulmes_Spring_3'...")
        brand_data = {
            "brand_name": "Oulmes_Spring_3",
            "pH": 6.8, "turbidity": 0.2, "conductivity": 350.0, "TDS": 280.0,
            "hardness": 120.0, "chloride": 40.0, "sulfate": 35.0, "nitrate": 4.0,
            "temperature": 16.0, "water_type": "Spring",
            "company": "Oulmes", "region": "Atlas"
        }
        data = json.dumps(brand_data).encode('utf-8')
        req = urllib.request.Request(f"{BASE_URL}/v1/water-brands", data=data, 
                                     headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {token}'})
        try:
            with urllib.request.urlopen(req) as f:
                if f.status == 201:
                    print("✅ Brand added via API successfully!")
        except urllib.error.HTTPError as e:
            if e.code == 409:
                print("ℹ️ Brand already exists.")
            else:
                print(f"❌ Failed to add brand: {e.read().decode()}")
                return

        # 3. Check CSV
        print(f"Checking CSV for persistence...")
        if CSV_PATH.exists():
            with open(CSV_PATH, 'r', encoding='utf-8') as f:
                if "Oulmes_Spring_3" in f.read():
                    print("✅ Found 'Oulmes_Spring_3' in CSV! Persistence verified.")
                else:
                    print("❌ Brand NOT FOUND in CSV.")
        else:
            print("❌ CSV not found.")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_expert_add_brand()
