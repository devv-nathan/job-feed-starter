# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed, and `app.py` serves it via FastAPI.

## Run locally
```bash
pip install -r requirements.txt
pytest -q
uvicorn app:app --reload
```
Then visit `http://127.0.0.1:8000/jobs?city=Pune&q=analyst` (or `/docs` for interactive Swagger UI).
