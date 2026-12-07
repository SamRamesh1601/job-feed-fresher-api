# Notes
1. What broke: `min_years` took the LAST number ("0-2 yrs" -> 2, "1-3 years" -> 3), so those freshers were dropped from the feed.
2. What broke: `normalize_city` looked up aliases case-sensitively ("Bangalore"/"PUNE" skipped the alias map), and `dedupe` compared raw company/title/city, so "DATA ANALYST" in "pune" survived as a duplicate.
3. Changed: `min_years` now takes the smallest number; city and dedupe comparisons use casefold + whitespace trim; the dedupe key uses the normalised city (Bangalore == Bengaluru). URL is not in the key, so tracking params no longer matter.
4. Added `search(jobs, city, role_contains, fresher_only=True)`: case-insensitive, city goes through the same aliases, sorted newest first by posted_on (id as tie-break), never mutates the input.
5. Added Flask `GET /jobs?city=&q=` (+ optional `fresher_only=false`) in app.py. OpenAPI 3 spec in openapi.json, served at /openapi.json with Swagger UI at /docs (a test checks every route is documented). 12 extra tests in tests/test_search.py; the given tests are untouched.
6. Judgement call: I treat "accepts 0 or 1 years" literally, so "1-3 years" counts as fresher but "2+ years" does not. The sheet is silent on "1-3", I read the issue text as saying yes.
7. Threw away: a regex-heavy parser for "0 to 1 year" style strings (plain `\d+` plus min() is enough), and a frontend page (backend track only).
8. Not done: I did not deploy the API (run `python app.py` or `gunicorn app:app`). Experience strings I have not seen (e.g. "6 months") return None and are excluded.
