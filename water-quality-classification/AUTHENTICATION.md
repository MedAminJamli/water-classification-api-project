# Authentication & Authorization Guide

## Overview

The Water Quality Classification API uses JWT (JSON Web Tokens) for authentication and role-based access control (RBAC).

## User Roles

### Expert
- **Full Access**: Can perform all operations
- **Permissions**:
  - ✅ Add new water brands (POST)
  - ✅ Predict water quality (PUT)
  - ✅ Access all GET endpoints
  - ✅ Search and retrieve water brands

### Client
- **Limited Access**: Read-only operations + prediction
- **Permissions**:
  - ✅ Predict water quality (PUT)
  - ✅ Access all GET endpoints
  - ✅ Search and retrieve water brands
  - ❌ Cannot add new water brands

## Default Users

| Username | Password | Role | User ID |
|----------|----------|------|---------|
| `expert` | `expert123` | Expert | expert_001 |
| `client` | `client123` | Client | client_001 |

**⚠️ Important**: These are default credentials for development. Change them in production!

## Authentication Flow

### Step 1: Login

**Endpoint:** `POST /api/v1/login`

**Request:**
```json
{
  "username": "expert",
  "password": "expert123"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiZXhwZXJ0XzAwMSIsInVzZXJuYW1lIjoiZXhwZXJ0Iiwicm9sZSI6ImV4cGVydCIsImV4cCI6MTcwNDE2MDAwMCwiaWF0IjoxNzA0MDU2MDAwfQ...",
  "user": {
    "username": "expert",
    "role": "expert",
    "user_id": "expert_001"
  }
}
```

### Step 2: Use Token

Include the token in the `Authorization` header for protected endpoints:

```
Authorization: Bearer <your-token-here>
```

**Example with cURL:**
```bash
curl -X PUT "http://localhost:8000/api/v1/predict" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{...}'
```

**Example with Python:**
```python
import requests

headers = {"Authorization": f"Bearer {token}"}
response = requests.put(url, json=data, headers=headers)
```

## Token Details

- **Algorithm**: HS256
- **Expiration**: 7 days
- **Format**: JWT (JSON Web Token)
- **Contains**: user_id, username, role, expiration time

## Endpoint Access Matrix

| Endpoint | Method | Public | Client | Expert |
|----------|--------|--------|--------|--------|
| `/api/v1/health` | GET | ✅ | ✅ | ✅ |
| `/api/v1/login` | POST | ✅ | ✅ | ✅ |
| `/api/v1/rules` | GET | ✅ | ✅ | ✅ |
| `/api/v1/predict` | PUT | ❌ | ✅ | ✅ |
| `/api/v1/water-brands` | POST | ❌ | ❌ | ✅ |
| `/api/v1/water-brands/<name>` | GET | ✅ | ✅ | ✅ |
| `/api/v1/water-brands/search` | GET | ✅ | ✅ | ✅ |

## Error Responses

### 401 Unauthorized
```json
{
  "error": "Authentication required. Provide token in Authorization header."
}
```

**Causes:**
- Missing Authorization header
- Invalid token format
- Expired token
- Invalid token signature

### 403 Forbidden
```json
{
  "error": "Access denied. Required role: expert"
}
```

**Causes:**
- Valid token but insufficient permissions
- Client trying to access Expert-only endpoint

## Security Best Practices

1. **Never commit tokens** to version control
2. **Use HTTPS** in production
3. **Change default passwords** before deployment
4. **Set strong JWT secret key** via environment variable
5. **Implement token refresh** for production
6. **Monitor failed authentication attempts**
7. **Use environment variables** for sensitive data

## Environment Variables

Set the JWT secret key in production:

```bash
export JWT_SECRET_KEY="your-very-secure-secret-key-here"
```

Or in `.env` file:
```
JWT_SECRET_KEY=your-very-secure-secret-key-here
```

## Testing Authentication

### Test Expert Login
```bash
curl -X POST http://localhost:8000/api/v1/login \
  -H "Content-Type: application/json" \
  -d '{"username": "expert", "password": "expert123"}'
```

### Test Client Login
```bash
curl -X POST http://localhost:8000/api/v1/login \
  -H "Content-Type: application/json" \
  -d '{"username": "client", "password": "client123"}'
```

### Test Protected Endpoint (Expert)
```bash
# First get token, then use it
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/login \
  -H "Content-Type: application/json" \
  -d '{"username": "expert", "password": "expert123"}' | jq -r '.token')

curl -X POST http://localhost:8000/api/v1/water-brands \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{...}'
```

### Test Access Denied (Client trying Expert endpoint)
```bash
# Get client token
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/login \
  -H "Content-Type: application/json" \
  -d '{"username": "client", "password": "client123"}' | jq -r '.token')

# Try to add water brand (should fail with 403)
curl -X POST http://localhost:8000/api/v1/water-brands \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{...}'
```

## Token Verification

You can verify a token's contents (without secret) using online JWT decoders, but to verify signature you need the secret key.

Token payload structure:
```json
{
  "user_id": "expert_001",
  "username": "expert",
  "role": "expert",
  "exp": 1704160000,
  "iat": 1704056000
}
```
