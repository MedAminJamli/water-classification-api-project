"""
Simple test script to verify API endpoints are working.
Run this after starting the API to test all endpoints.
"""

import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test the health check endpoint."""
    print("Testing health check endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        print("✓ Health check passed")
        return True
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False

def test_rules_endpoint():
    """Test the rules endpoint."""
    print("Testing rules endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/rules")
        assert response.status_code == 200
        data = response.json()
        assert "total_rules" in data
        assert "rules" in data
        print("✓ Rules endpoint passed")
        return True
    except Exception as e:
        print(f"✗ Rules endpoint failed: {e}")
        return False

def test_predict_drinkable():
    """Test prediction with drinkable water."""
    print("Testing predict endpoint with drinkable water...")
    try:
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
        response = requests.post(f"{BASE_URL}/api/v1/predict", json=data)
        assert response.status_code == 200
        result = response.json()
        assert result["prediction"] == "Drinkable"
        assert result["confidence"] == 1.0
        print("✓ Predict endpoint (drinkable) passed")
        return True
    except Exception as e:
        print(f"✗ Predict endpoint (drinkable) failed: {e}")
        return False

def test_predict_non_drinkable():
    """Test prediction with non-drinkable water."""
    print("Testing predict endpoint with non-drinkable water...")
    try:
        data = {
            "pH": 9.0,
            "Turbidity": 8.0,
            "Conductivity": 600,
            "TDS": 650,
            "Hardness": 200,
            "Chloride": 300,
            "Sulfate": 300,
            "Nitrate": 60,
            "Temperature": 25.0
        }
        response = requests.post(f"{BASE_URL}/api/v1/predict", json=data)
        assert response.status_code == 200
        result = response.json()
        assert result["prediction"] == "Non-Drinkable"
        assert len(result["failed_parameters"]) > 0
        print("✓ Predict endpoint (non-drinkable) passed")
        return True
    except Exception as e:
        print(f"✗ Predict endpoint (non-drinkable) failed: {e}")
        return False

def test_validation_error():
    """Test validation error handling."""
    print("Testing validation error handling...")
    try:
        data = {
            "pH": 15.0,  # Invalid pH
            "Turbidity": 2.5,
            "Conductivity": 450,
            "TDS": 320,
            "Hardness": 180,
            "Chloride": 120,
            "Sulfate": 85,
            "Nitrate": 15,
            "Temperature": 22.5
        }
        response = requests.post(f"{BASE_URL}/api/v1/predict", json=data)
        assert response.status_code == 400
        print("✓ Validation error handling passed")
        return True
    except Exception as e:
        print(f"✗ Validation error handling failed: {e}")
        return False

def main():
    """Run all tests."""
    print("=" * 50)
    print("Water Quality Classification API - Test Suite")
    print("=" * 50)
    print()
    
    tests = [
        test_health_check,
        test_rules_endpoint,
        test_predict_drinkable,
        test_predict_non_drinkable,
        test_validation_error
    ]
    
    results = []
    for test in tests:
        results.append(test())
        print()
    
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All tests passed!")
        return 0
    else:
        print("✗ Some tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())
