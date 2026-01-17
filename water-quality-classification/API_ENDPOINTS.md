# API Endpoints Documentation

Complete list of all available API endpoints for the Water Quality Classification API.

## Base URL
```
http://localhost:8000
```

## Endpoints

### 1. Root Endpoint
**GET** `/`

Returns API information and available endpoints.

**Response:**
```json
{
  "message": "Water Quality Classification API",
  "version": "1.0.0",
  "documentation": "/api-docs",
  "health_check": "/api/v1/health",
  "predict": "/api/v1/predict",
  "rules": "/api/v1/rules"
}
```

---

### 2. Swagger Documentation
**GET** `/api-docs`

Interactive Swagger UI for exploring and testing all API endpoints.

**Access:** Open in browser at `http://localhost:8000/api-docs`

---

### 3. Health Check
**GET** `/api/v1/health`

Check if the API is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "message": "Water Quality Classification API is running"
}
```

**Status Codes:**
- `200 OK` - API is healthy

---

### 4. Get Classification Rules
**GET** `/api/v1/rules`

Get information about all water quality classification rules and their thresholds.

**Response:**
```json
{
  "total_rules": 6,
  "rules": {
    "pH": {
      "min": 6.5,
      "max": 8.5,
      "description": "pH must be between 6.5 and 8.5"
    },
    "Turbidity": {
      "max": 5.0,
      "description": "Turbidity must be ≤ 5 NTU"
    },
    "TDS": {
      "max": 500.0,
      "description": "TDS must be ≤ 500 mg/L"
    },
    "Nitrate": {
      "max": 50.0,
      "description": "Nitrate must be ≤ 50 mg/L"
    },
    "Chloride": {
      "max": 250.0,
      "description": "Chloride must be ≤ 250 mg/L"
    },
    "Sulfate": {
      "max": 250.0,
      "description": "Sulfate must be ≤ 250 mg/L"
    }
  }
}
```

**Status Codes:**
- `200 OK` - Rules retrieved successfully
- `500 Internal Server Error` - Server error

---

### 5. Predict Water Quality
**POST** `/api/v1/predict`

Classify water quality as Drinkable or Non-Drinkable based on physicochemical parameters.

**Request Body:**
```json
{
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
```

**Request Parameters:**
| Parameter | Type | Required | Range | Description |
|-----------|------|----------|-------|-------------|
| pH | float | Yes | 0-14 | pH level |
| Turbidity | float | Yes | ≥ 0 | Turbidity in NTU |
| Conductivity | float | Yes | ≥ 0 | Conductivity in µS/cm |
| TDS | float | Yes | ≥ 0 | Total Dissolved Solids in mg/L |
| Hardness | float | Yes | ≥ 0 | Hardness in mg/L |
| Chloride | float | Yes | ≥ 0 | Chloride in mg/L |
| Sulfate | float | Yes | ≥ 0 | Sulfate in mg/L |
| Nitrate | float | Yes | ≥ 0 | Nitrate in mg/L |
| Temperature | float | Yes | -10 to 50 | Temperature in °C |

**Response (Success):**
```json
{
  "prediction": "Drinkable",
  "confidence": 1.0,
  "failed_parameters": []
}
```

**Response (Non-Drinkable):**
```json
{
  "prediction": "Non-Drinkable",
  "confidence": 0.67,
  "failed_parameters": ["Turbidity", "Nitrate"]
}
```

**Response (Validation Error):**
```json
{
  "error": "Validation failed",
  "details": {
    "pH": ["pH must be between 0 and 14"],
    "Turbidity": ["Turbidity must be a non-negative number"]
  }
}
```

**Status Codes:**
- `200 OK` - Prediction successful
- `400 Bad Request` - Validation error (missing or invalid parameters)
- `500 Internal Server Error` - Server error during prediction

---

## Example Requests

### cURL Examples

**Health Check:**
```bash
curl -X GET http://localhost:8000/api/v1/health
```

**Get Rules:**
```bash
curl -X GET http://localhost:8000/api/v1/rules
```

**Predict (Drinkable Water):**
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{
    "pH": 7.2,
    "Turbidity": 2.5,
    "Conductivity": 450,
    "TDS": 320,
    "Hardness": 180,
    "Chloride": 120,
    "Sulfate": 85,
    "Nitrate": 15,
    "Temperature": 22.5
  }'
```

**Predict (Non-Drinkable Water):**
```bash
curl -X POST http://localhost:8000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{
    "pH": 9.0,
    "Turbidity": 8.0,
    "Conductivity": 600,
    "TDS": 650,
    "Hardness": 200,
    "Chloride": 300,
    "Sulfate": 300,
    "Nitrate": 60,
    "Temperature": 25.0
  }'
```

### Python Example

```python
import requests

# Health check
response = requests.get("http://localhost:8000/api/v1/health")
print(response.json())

# Get rules
response = requests.get("http://localhost:8000/api/v1/rules")
print(response.json())

# Predict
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
response = requests.post("http://localhost:8000/api/v1/predict", json=data)
print(response.json())
```

---

## Classification Rules

Water is classified as **Drinkable** only if **ALL** of the following conditions are met:

1. **pH**: Between 6.5 and 8.5
2. **Turbidity**: ≤ 5 NTU
3. **TDS**: ≤ 500 mg/L
4. **Nitrate**: ≤ 50 mg/L
5. **Chloride**: ≤ 250 mg/L
6. **Sulfate**: ≤ 250 mg/L

If any rule fails, the water is classified as **Non-Drinkable**.

The confidence score is calculated as:
```
Confidence = (Total Rules - Failed Rules) / Total Rules
```

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK` - Request successful
- `400 Bad Request` - Invalid request (validation errors)
- `500 Internal Server Error` - Server error

Error responses include a JSON object with an `error` field and optional `details` field for validation errors.
