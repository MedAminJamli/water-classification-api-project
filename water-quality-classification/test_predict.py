"""Quick test for predict endpoint"""
import urllib.request
import json

# Test data
data = {
    "pH": 7.2,
    "Turbidity": 2.5,
    "Conductivity": 450,
    "TDS": 320,
    "Hardness": 180,
    "Chloride": 120,
    "Sulfate": 85,
    "Nitrate": 15,
    "Temperature": 22.5
}

# Make request
req = urllib.request.Request(
    'http://localhost:8000/api/v1/predict',
    data=json.dumps(data).encode('utf-8'),
    headers={'Content-Type': 'application/json'}
)

response = urllib.request.urlopen(req)
result = json.loads(response.read().decode())
print("Prediction Result:")
print(json.dumps(result, indent=2))
