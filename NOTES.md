# Notes
- **What broke:** `normalize_city` missed lowercase alias lookups; `min_years` picked the largest number (`2` in `"0-2 yrs"`) instead of the smallest; `dedupe` was case-sensitive and ignored city aliases.
- **What I changed:** Made `normalize_city` and `dedupe` case- and whitespace-insensitive (normalizing city aliases), fixed `min_years` to return `min(...)`, and added `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py`.
- **API & tests:** Added a minimal FastAPI app (`app.py`) serving `GET /jobs` (plus `/health` and `/`) sorted newest first with data/query error handling, and added `tests/test_search_and_api.py` without touching `tests/test_feed.py`.
- **What I threw away:** Omitted a database, in-memory cache layer, and frontend UI so the backend stays small and easy to modify live.
- **Limits:** Sorting assumes ISO `YYYY-MM-DD` `posted_on` dates, and `q` filters on job `title` only.
