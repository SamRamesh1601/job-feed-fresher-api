# job-feed-fresher-api

Fresher job feed built from `data/jobs.json`: cleaned, de-duplicated, searchable.

## Run
    pip install -r requirements.txt
    pytest -q
    python app.py        # https://job-feed-fresher-api.onrender.com/docs

## API
GET /jobs?city=Pune&q=analyst&fresher_only=true
Returns {count, jobs}, newest first. See /docs or openapi.json.

See NOTES.md for what broke and what changed.