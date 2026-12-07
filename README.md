# job-feed-fresher-api

Fresher job feed built from `data/jobs.json`: cleaned, de-duplicated, searchable.

## Run
    pip install -r requirements.txt
    pytest -q
    python app.py        # http://127.0.0.1:8000/docs

## API
GET /jobs?city=Pune&q=analyst&fresher_only=true
Returns {count, jobs}, newest first. See /docs or openapi.json.

See NOTES.md for what broke and what changed.