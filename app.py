"""GET /jobs?city=Pune&q=analyst  ->  JSON list of fresher jobs, newest first."""
import json, os
from pathlib import Path

from flask import Flask, Response, jsonify, request

from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load()  # loaded once at startup
SPEC = json.loads((Path(__file__).parent / "openapi.json").read_text(encoding="utf-8"))

DOCS_HTML = """<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Job Feed API docs</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css"></head>
<body><div id="ui"></div>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({url: "/openapi.json", dom_id: "#ui"});</script>
</body></html>"""


@app.get("/")
def index():
    return jsonify(status="ok", try_it="/jobs?city=Pune&q=analyst")


@app.get("/openapi.json")
def openapi():
    return jsonify(SPEC)


@app.get("/docs")
def docs():
    return Response(DOCS_HTML, mimetype="text/html")


@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher_only", "true").lower() not in ("false", "0", "no")
    result = search(
        JOBS,
        city=request.args.get("city"),
        role_contains=request.args.get("q"),
        fresher_only=fresher_only,
    )
    return jsonify(count=len(result), jobs=result)


if __name__ == "__main__":
    app.run(debug=False, port=int(os.environ.get("PORT", 8000)))
