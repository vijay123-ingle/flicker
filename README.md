# Flicker (starter)
Minimal starter repo for Flicker — a TikTok-like app.
Contains a FastAPI backend (server/) and a minimal React frontend (client/).
See .env.example for configuration. To run backend locally:

1. Install Python 3.11+, create venv:
   python -m venv .venv
   source .venv/bin/activate
2. Install requirements:
   pip install -r server/app/requirements.txt
3. Start MongoDB (or use the docker-compose included)
4. Run backend:
   uvicorn server.app.main:app --reload --port 8000
5. Frontend:
   cd client
   npm install
   npm start
