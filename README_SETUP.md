# Setup Guide

## Quick Start (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Seed Database
```bash
python database/seed.py
```

### 3. Run Backend
```bash
python flask_app.py
```

Backend runs on: http://localhost:5000

## Test Endpoints
```bash
# Register
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123"}'

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123"}'
```

## Files
- `database/models.py` - Database schema
- `database/seed.py` - Load questions/content
- `config/config.py` - Settings
- `utils/mastery.py` - Mastery calculations
- `utils/question_selector.py` - Rule-based selection
- `flask_app.py` - Main API server
