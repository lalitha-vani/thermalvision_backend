# Backend — Flask + OpenCV (MOCK MODE ready)

## Quick start (no camera needed)
1) Create a Python venv and install deps
```
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```
2) Create `.env` from `.env.example` and ensure:
```
MOCK_MODE=1
VIDEO_PATH=
```
3) Run:
```
python app.py
```
Open:
- http://localhost:5001/api/health
- http://localhost:5001/api/stats
- http://localhost:5001/api/video_feed
