# Water Quality Classification API

A production-ready REST API for classifying water quality as **Drinkable** or **Non-Drinkable** using rule-based logic derived from physicochemical parameters. Includes authentication, authorization, and water brand management.

## 📋 Project Overview

This API implements a rule-based classification system that evaluates water samples against established quality thresholds. The system analyzes multiple physicochemical parameters and provides a classification along with a confidence score based on the percentage of rules satisfied.

### Key Features

- **Rule-Based Classification**: Uses fixed thresholds based on WHO and EPA drinking water standards
- **Authentication & Authorization**: JWT-based authentication with role-based access control (Expert/Client)
- **RESTful API**: Flask-based endpoints with JSON responses
- **Input Validation**: Marshmallow schemas ensure data integrity
- **Confidence Scoring**: Calculates prediction confidence based on rules passed
- **Water Brand Management**: Store and search water brands with measurements
- **Production-Ready**: Clean architecture, error handling, and logging

## 🏗️ Project Structure

```
water-quality-classification/
├── data/
│   ├── raw/
│   │   └── water_quality.csv          # Raw dataset
│   └── processed/
│       └── cleaned_data.csv           # Processed dataset
│
├── app/
│   ├── main.py                        # Flask application entry point
│   ├── models/
│   │   ├── user.py                    # User model and authentication
│   │   └── water_brand.py             # Water brand data model
│   ├── middleware/
│   │   └── auth.py                    # Authentication decorators
│   ├── routes/
│   │   ├── predict.py                 # Prediction endpoints
│   │   ├── auth.py                    # Authentication endpoints
│   │   └── water_brands.py            # Water brand management
│   ├── schemas/
│   │   └── water_input.py             # Marshmallow validation schemas
│   └── services/
│       └── predictor.py               # Rule-based prediction logic
│
├── utils/
│   ├── preprocessing.py               # Data cleaning utilities
│   └── metrics.py                     # Classification metrics and rules
│
├── requirements.txt                   # Python dependencies
├── README.md                          # This file
└── .env                               # Environment configuration
```

## ⚖️ Classification Logic

The system uses **rule-based thresholds** to classify water quality. Water is classified as **Drinkable** only if **all** of the following conditions are met:

| Parameter | Threshold | Description |
|-----------|-----------|-------------|
| **pH** | 6.5 - 8.5 | pH must be within acceptable range |
| **Turbidity** | ≤ 5 NTU | Maximum turbidity level |
| **TDS** | ≤ 500 mg/L | Total Dissolved Solids limit |
| **Nitrate** | ≤ 50 mg/L | Maximum nitrate concentration |
| **Chloride** | ≤ 250 mg/L | Maximum chloride level |
| **Sulfate** | ≤ 250 mg/L | Maximum sulfate concentration |

### Classification Rules

- **Drinkable**: All 6 rules pass
- **Non-Drinkable**: One or more rules fail

### Confidence Score

The confidence score is calculated as:
```
Confidence = (Total Rules - Failed Rules) / Total Rules
```

For example:
- All rules pass: Confidence = 1.0 (100%)
- 5 rules pass, 1 fails: Confidence = 0.83 (83%)
- 3 rules pass, 3 fail: Confidence = 0.50 (50%)

## 🔐 Authentication & Authorization

The API uses JWT (JSON Web Tokens) for authentication. Two user roles are available:

### User Roles

1. **Expert** - Full access to all endpoints
   - Can add new water brands (POST)
   - Can predict water quality (PUT)
   - Can access all GET endpoints

2. **Client** - Limited access
   - Can only access GET methods
   - Can predict water quality (PUT)
   - Cannot add new water brands

### Default Users

**Expert User:**
- Username: `expert`
- Password: `expert123`

**Client User:**
- Username: `client`
- Password: `client123`

### Getting a Token

1. **Login to get a token:**
   ```bash
   POST /api/v1/login
   {
     "username": "expert",
     "password": "expert123"
   }
   ```

2. **Use the token in requests:**
   Add the token to the `Authorization` header:
   ```
   Authorization: Bearer <your-token-here>
   ```

Tokens expire after 7 days.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd water-quality-classification
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the API

1. **Start the development server:**
   ```bash
   python app/main.py
   ```
   
   Or using Flask CLI:
   ```bash
   flask --app app.main run --host 0.0.0.0 --port 8000 --reload
   ```

2. **Access the API:**
   - API Base URL: `http://localhost:8000`
   - Swagger Documentation: `http://localhost:8000/api-docs`
   - Health Check: `http://localhost:8000/api/v1/health`
   - Rules Info: `http://localhost:8000/api/v1/rules`
   - Predict Endpoint: `http://localhost:8000/api/v1/predict`

### Running with Docker

1. **Build and run with Docker Compose:**
   ```bash
   docker-compose up --build
   ```
   
   Or run in detached mode:
   ```bash
   docker-compose up -d --build
   ```

2. **Or build and run with Docker directly:**
   ```bash
   # Build the image
   docker build -t water-quality-api .
   
   # Run the container
   docker run -p 8000:8000 water-quality-api
   ```

3. **Access the API:**
   - Swagger Documentation: `http://localhost:8000/api-docs`
   - Health Check: `http://localhost:8000/api/v1/health`
   - All endpoints are available as above

## 📡 API Endpoints

### Swagger Documentation

**GET** `/api-docs`

Interactive Swagger UI documentation for all API endpoints. Visit this URL in your browser to explore and test the API.

### 1. Health Check

**GET** `/api/v1/health`

Check if the API is running.

**Response:**
```json
{
  "status": "healthy",
  "message": "Water Quality Classification API is running"
}
```

### 2. Get Classification Rules

**GET** `/api/v1/rules`

Get information about the water quality classification rules and thresholds.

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
    ...
  }
}
```

### 3. Predict Water Quality

**POST** `/api/v1/predict`

Classify water quality based on physicochemical parameters.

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

**Response:**
```json
{
  "prediction": "Drinkable",
  "confidence": 1.0,
  "failed_parameters": []
}
```

**Example with Failed Parameters:**
```json
{
  "prediction": "Non-Drinkable",
  "confidence": 0.67,
  "failed_parameters": ["Turbidity", "Nitrate"]
}
```

## 📝 Example Usage

### Step 1: Login to Get Token

```bash
curl -X POST "http://localhost:8000/api/v1/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "expert",
    "password": "expert123"
  }'
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "username": "expert",
    "role": "expert"
  }
}
```

### Step 2: Use Token for Authenticated Requests

#### Predict Water Quality (PUT)

```bash
curl -X PUT "http://localhost:8000/api/v1/predict" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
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

#### Add Water Brand (Expert Only)

```bash
curl -X POST "http://localhost:8000/api/v1/water-brands" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_EXPERT_TOKEN_HERE" \
  -d '{
    "brand_name": "AquaPure",
    "pH": 7.2,
    "turbidity": 2.5,
    "conductivity": 450,
    "TDS": 320,
    "hardness": 180,
    "chloride": 120,
    "sulfate": 85,
    "nitrate": 15,
    "temperature": 22.5,
    "water_type": "Mineral",
    "company": "AquaCorp"
  }'
```

#### Get Water Brand by Name (Public)

```bash
curl -X GET "http://localhost:8000/api/v1/water-brands/AquaPure"
```

#### Search Water Brands (Public)

```bash
curl -X GET "http://localhost:8000/api/v1/water-brands/search?characteristic=pH&value=7.0&operator=gte"
```

### Using Python

```python
import requests

BASE_URL = "http://localhost:8000"

# Step 1: Login
login_response = requests.post(
    f"{BASE_URL}/api/v1/login",
    json={"username": "expert", "password": "expert123"}
)
token = login_response.json()["token"]
headers = {"Authorization": f"Bearer {token}"}

# Step 2: Predict Water Quality (PUT)
predict_response = requests.put(
    f"{BASE_URL}/api/v1/predict",
    json={
        "pH": 7.2,
        "Turbidity": 2.5,
        "Conductivity": 450,
        "TDS": 320,
        "Hardness": 180,
        "Chloride": 120,
        "Sulfate": 85,
        "Nitrate": 15,
        "Temperature": 22.5
    },
    headers=headers
)
result = predict_response.json()
print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']}")

# Step 3: Add Water Brand (Expert only)
add_brand_response = requests.post(
    f"{BASE_URL}/api/v1/water-brands",
    json={
        "brand_name": "AquaPure",
        "pH": 7.2,
        "turbidity": 2.5,
        "conductivity": 450,
        "TDS": 320,
        "hardness": 180,
        "chloride": 120,
        "sulfate": 85,
        "nitrate": 15,
        "temperature": 22.5
    },
    headers=headers
)
print(add_brand_response.json())

# Step 4: Get Water Brand (Public - no auth needed)
brand_response = requests.get(f"{BASE_URL}/api/v1/water-brands/AquaPure")
print(brand_response.json())

# Step 5: Search Water Brands (Public)
search_response = requests.get(
    f"{BASE_URL}/api/v1/water-brands/search",
    params={"characteristic": "pH", "value": 7.0, "operator": "gte"}
)
print(search_response.json())
```

### Using JavaScript (Fetch)

```javascript
const response = await fetch('http://localhost:8000/api/v1/predict', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    pH: 7.2,
    Turbidity: 2.5,
    Conductivity: 450,
    TDS: 320,
    Hardness: 180,
    Chloride: 120,
    Sulfate: 85,
    Nitrate: 15,
    Temperature: 22.5
  })
});

const result = await response.json();
console.log(result);
```

## 🔍 Input Validation

The API uses Marshmallow for automatic input validation:

- **pH**: Must be between 0 and 14
- **Turbidity**: Must be ≥ 0 (NTU)
- **Conductivity**: Must be ≥ 0 (µS/cm)
- **TDS**: Must be ≥ 0 (mg/L)
- **Hardness**: Must be ≥ 0 (mg/L)
- **Chloride**: Must be ≥ 0 (mg/L)
- **Sulfate**: Must be ≥ 0 (mg/L)
- **Nitrate**: Must be ≥ 0 (mg/L)
- **Temperature**: Must be between -10 and 50°C

Invalid inputs will return a 400 Bad Request error with validation details.

## 🔒 Security

### Authentication Flow

1. **Login**: POST `/api/v1/login` with username and password
2. **Receive Token**: JWT token valid for 7 days
3. **Use Token**: Include in `Authorization: Bearer <token>` header for protected endpoints

### Authorization

- **Public Endpoints**: No authentication required
  - Health check, Rules, Get water brand, Search water brands

- **Authenticated Endpoints**: Require valid token
  - PUT `/api/v1/predict` (Expert or Client)

- **Expert-Only Endpoints**: Require Expert role
  - POST `/api/v1/water-brands`

### Error Responses

- **401 Unauthorized**: Missing or invalid token
- **403 Forbidden**: Valid token but insufficient permissions
- **400 Bad Request**: Validation errors
- **404 Not Found**: Resource not found
- **409 Conflict**: Resource already exists (e.g., duplicate brand name)

## 🧪 Testing

### Test with Drinkable Water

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

Expected: `"prediction": "Drinkable"`, `"confidence": 1.0`

### Test with Non-Drinkable Water

```json
{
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
```

Expected: `"prediction": "Non-Drinkable"`, multiple failed parameters

## 📊 Dataset

The project includes sample data in `data/raw/water_quality.csv`. This dataset is used for:
- Analysis and validation
- Testing classification rules
- Development and debugging

**Note**: The dataset is not used for training (this is a rule-based system, not ML-based).

## 🛠️ Development

### Code Structure

- **One file = one responsibility**: Each module has a single, clear purpose
- **Type hints**: All functions include type annotations
- **Error handling**: Comprehensive exception handling and logging
- **Documentation**: Inline comments and docstrings

### Adding New Rules

To add new classification rules:

1. Update `utils/metrics.py` → `get_rule_thresholds()` function
2. Add validation logic in `utils/metrics.py` → `evaluate_parameter()`
3. The predictor will automatically include the new rule

## 📄 License

This project is provided as-is for educational and development purposes.

## 🤝 Contributing

When contributing:
1. Follow the existing code structure
2. Add type hints to all functions
3. Include docstrings for new functions
4. Test your changes thoroughly

## 📞 Support

For issues or questions, test the API endpoints using the examples provided above.

---

**Built with Flask** | **Rule-Based Classification** | **Production-Ready**

