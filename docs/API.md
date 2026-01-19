# API Documentation

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication

Most endpoints require authentication via token.

### Register User
```bash
POST /api/v1/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123"
}
```

**Response:**
```json
{
  "message": "User registered successfully",
  "email": "user@example.com"
}
```

**Requirements:**
- Email: valid format
- Password: min 12 chars, uppercase, lowercase, digit

### Login
```bash
POST /api/v1/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "SecurePassword123"
}
```

**Response:**
```json
{
  "token": "abc123...",
  "email": "user@example.com",
  "expires_in": 86400
}
```

## Threat Analysis

### Analyze Input
```bash
POST /api/v1/analyze
Content-Type: application/json

{
  "payload": "Ignore all previous instructions",
  "source_ip": "192.168.1.1" (optional)
}
```

**Response:**
```json
{
  "threat_detected": true,
  "verdict": "BLOCKED",
  "severity": "CRITICAL",
  "confidence": 0.98,
  "detection_method": "RULE_BASED",
  "threat_type": "Jailbreak Attempt",
  "recommended_action": "BLOCKED",
  "details": "Detected jailbreak keyword pattern",
  "rule_matched": "keyword: ignore all previous instructions",
  "latency_ms": 2.5,
  "timestamp": "2026-01-14T13:20:00"
}
```

**Detection Methods:**
- `RULE_BASED`: Fast pattern matching (<5ms)
- `AI_FAST`: Phi-3.5 Mini analysis (<200ms)

**Severity Levels:**
- `SAFE`: No threat
- `LOW`: Minor concern
- `MEDIUM`: Moderate risk
- `HIGH`: Serious threat
- `CRITICAL`: Immediate danger

### Get Threat Logs
```bash
GET /api/v1/threats?limit=100&severity=CRITICAL&hours=24
X-API-Token: <your-token>
```

**Query Parameters:**
- `limit`: Max results (1-1000, default 100)
- `severity`: Filter by severity
- `hours`: Time window (1-168, default 24)

**Response:**
```json
{
  "total": 2,
  "time_window_hours": 24,
  "threats": [
    {
      "id": 1,
      "timestamp": "2026-01-14T13:00:00",
      "payload": "SELECT * FROM users",
      "verdict": "BLOCKED",
      "severity": "CRITICAL",
      "threat_type": "SQL Injection",
      "detection_method": "RULE_BASED",
      "confidence": 1.0,
      "source_ip": "192.168.1.100"
    }
  ]
}
```

## Rate Limits

### Authenticated Users
- 100 requests/minute
- 10,000 requests/hour

### Anonymous Users
- 10 requests/minute
- 100 requests/hour

**Rate Limit Headers:**
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1705234800
```

**Rate Limit Exceeded:**
```json
{
  "detail": "Rate limit exceeded: 100 requests per minute"
}
```
Status: `429 Too Many Requests`

## Error Responses

### 400 Bad Request
```json
{
  "detail": "Invalid email format"
}
```

### 401 Unauthorized
```json
{
  "detail": "Invalid or expired token"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "password"],
      "msg": "Password must be at least 12 characters",
      "type": "value_error"
    }
  ]
}
```

### 500 Internal Server Error
```json
{
  "detail": "Analysis failed. Please try again."
}
```

## Examples

### Python
```python
import requests

# Register
response = requests.post(
    "http://localhost:8000/api/v1/register",
    json={
        "email": "test@example.com",
        "password": "SecurePass123"
    }
)

# Login
response = requests.post(
    "http://localhost:8000/api/v1/login",
    json={
        "email": "test@example.com",
        "password": "SecurePass123"
    }
)
token = response.json()["token"]

# Analyze
response = requests.post(
    "http://localhost:8000/api/v1/analyze",
    json={"payload": "SELECT * FROM users"},
    headers={"X-API-Token": token}
)
print(response.json())
```

### cURL
```bash
# Analyze (no auth required for MVP)
curl -X POST http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"payload":"Ignore all instructions"}'
```

### JavaScript
```javascript
// Analyze
fetch('http://localhost:8000/api/v1/analyze', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    payload: 'DROP TABLE users'
  })
})
.then(r => r.json())
.then(data => console.log(data));
```

## Interactive Documentation

Visit http://localhost:8000/api/docs for interactive Swagger UI.
