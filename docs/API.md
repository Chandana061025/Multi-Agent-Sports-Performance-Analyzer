# API Documentation

## Base URL
```
http://127.0.0.1:8001/api
```

## Authentication

### Login
**POST** `/login`

Authenticate user and create session.

**Request Body:**
```json
{
  "username": "normaluser",
  "password": "password123",
  "role": "normal"  // or "owner"
}
```

**Response (200):**
```json
{
  "success": true,
  "user": {
    "username": "normaluser",
    "role": "normal"
  },
  "token": "session-1"
}
```

**Error (401):**
```json
{
  "error": "Invalid credentials"
}
```

### Logout
**POST** `/logout`

Clear user session.

**Response (200):**
```json
{
  "success": true
}
```

## Player Analysis

### Analyze Single Player
**POST** `/analyze_player`

Analyze a single player's performance and save to database.

**Request Body (Football Example):**
```json
{
  "sport": "football",
  "player_data": {
    "player_name": "John Doe",
    "team": "FC Example",
    "minutes": 90,
    "goals": 2,
    "assists": 1,
    "shots": 6,
    "shots_on_target": 3,
    "pass_accuracy": 82,
    "key_passes": 2,
    "tackles": 1,
    "interceptions": 0,
    "dribbles": 3,
    "xg": 0.9
  }
}
```

**Response (200):**
```json
{
  "success": true,
  "player": {
    "name": "John Doe",
    "team": "FC Example",
    "sport": "football"
  },
  "kpis": {
    "relevance": 65.4,
    "contribution": 72.3,
    "consistency": 50.0,
    "combined": 62.8,
    "category": "Average"
  },
  "saved": true
}
```

### Bulk Upload
**POST** `/upload_file`

Upload CSV file for bulk player analysis.

**Content-Type:** `multipart/form-data`

**Form Data:**
- `file`: CSV file
- `sport`: "football" | "basketball" | "cricket"

**Response (200):**
```json
{
  "success": true,
  "total": 50,
  "saved": 48,
  "errors": [
    "Row 12: Missing required field 'goals'",
    "Row 35: Invalid value for 'minutes'"
  ]
}
```

### View Database
**GET** `/view_database`

Retrieve all player records with optional filtering.

**Query Parameters:**
- `sport` (optional): Filter by sport
- `limit` (optional): Maximum records to return (default: 200)

**Example:**
```
GET /api/view_database?sport=football&limit=100
```

**Response (200):**
```json
{
  "success": true,
  "players": [
    {
      "id": 1,
      "name": "John Doe",
      "team": "FC Example",
      "sport": "football",
      "relevance": 65.4,
      "contribution": 72.3,
      "consistency": 50.0,
      "combined_score": 62.8,
      "performance_level": "Average",
      "created_at": "2025-01-29T12:00:00"
    }
  ],
  "count": 1
}
```

### Player History
**GET** `/player_history`

Get historical performance data for a specific player.

**Query Parameters:**
- `name` (required): Player name

**Example:**
```
GET /api/player_history?name=John%20Doe
```

**Response (200):**
```json
{
  "success": true,
  "history": [
    {
      "id": 1,
      "name": "John Doe",
      "team": "FC Example",
      "sport": "football",
      "relevance": 65.4,
      "contribution": 72.3,
      "consistency": 50.0,
      "combined_score": 62.8,
      "performance_level": "Average",
      "created_at": "2025-01-29T12:00:00"
    }
  ],
  "count": 1
}
```

### Dashboard Stats
**GET** `/dashboard_stats`

Get aggregated KPI statistics.

**Query Parameters:**
- `sport` (optional): Filter by sport

**Example:**
```
GET /api/dashboard_stats?sport=football
```

**Response (200):**
```json
{
  "success": true,
  "stats": {
    "avg_relevance": 65.4,
    "avg_contribution": 62.7,
    "avg_consistency": 50.0,
    "total_players": 1
  }
}
```

## Health Check

### Health
**GET** `/`

Check if backend is running.

**Response (200):**
```json
{
  "message": "Backend running successfully!"
}
```

## Error Responses

All endpoints may return these error codes:

- **400 Bad Request**: Invalid input data
- **401 Unauthorized**: Authentication required
- **404 Not Found**: Resource not found
- **500 Internal Server Error**: Server error

**Error Format:**
```json
{
  "error": "Error message description"
}
```

## Rate Limiting

Currently no rate limiting implemented. Recommended for production deployment.

## CORS

CORS is enabled for all origins in development mode. Configure appropriately for production.
