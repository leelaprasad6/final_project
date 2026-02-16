# Frontend Setup - Phase 2

## Quick Start

```bash
# 1. Install dependencies
npm install

# 2. Start development server  
npm start
```

Frontend runs on: **http://localhost:3000**

## Backend Required

Make sure backend is running first:

```bash
cd adaptive-quiz-backend-complete
python flask_app_COMPLETE.py
```

Backend should be on: **http://localhost:5000**

## Features Included

✅ **Auth**
- Login
- Register  
- Protected routes

✅ **Assessment**
- 30-question initial assessment
- Real-time progress tracking

✅ **Adaptive Quiz**
- 25-question adaptive quiz
- Instant feedback
- Difficulty indicators

✅ **Dashboard**
- Stats overview
- Subject cards
- Weak topics display

✅ **Recommendations**
- Post-quiz summary
- Weak areas
- Suggested content

## File Structure

```
src/
├── components/
│   ├── Auth/
│   │   ├── Login.jsx
│   │   └── Register.jsx
│   ├── Dashboard/
│   │   └── Dashboard.jsx
│   ├── Quiz/
│   │   ├── InitialAssessment.jsx
│   │   └── AdaptiveQuiz.jsx
│   └── Recommendations/
│       └── Recommendations.jsx
├── services/
│   └── api.js
├── store/
│   └── useAuthStore.js
├── App.js
├── index.js
└── index.css
```

## Test Flow

1. Register new user → redirects to Assessment
2. Complete 30-question assessment  
3. Dashboard shows stats
4. Click subject → 25-question adaptive quiz
5. Quiz ends → Recommendations page

## Notes

- This is Phase 2 MVP (functional, minimal styling)
- Analytics charts will be added in future phase
- Backend must be running on port 5000
- Frontend runs on port 3000 (default)

## Troubleshooting

**CORS errors?**  
Make sure backend has CORS enabled for localhost:3000

**Can't connect?**  
Check backend is running: `curl http://localhost:5000/api/health`

**Build errors?**  
Delete node_modules and package-lock.json, then `npm install` again
