from app import app
from jobfeed.feed import load, search, fresher_feed, min_years, is_fresher, normalize_city

JOBS = load()


def test_min_years_variants():
    assert min_years("0 to 1 year") == 0
    assert min_years("Freshers welcome") == 0
    assert min_years("2+ years") == 2
    assert min_years("3-5 years") == 3
    assert min_years("") is None


def test_one_to_three_is_fresher_but_two_plus_is_not():
    assert is_fresher({"experience": "1-3 years"})
    assert not is_fresher({"experience": "2+ years"})


def test_search_city_case_and_alias():
    a = search(JOBS, city="pune")
    b = search(JOBS, city="PUNE")
    assert a and a == b
    assert all(j["city"] == "Pune" for j in a)
    assert search(JOBS, city="bangalore") == search(JOBS, city="Bengaluru")


def test_search_role_contains_is_case_insensitive():
    r = search(JOBS, role_contains="ANALYST")
    assert r and all("analyst" in j["title"].lower() for j in r)


def test_search_sorted_newest_first():
    dates = [j["posted_on"] for j in search(JOBS)]
    assert dates == sorted(dates, reverse=True)


def test_search_default_matches_fresher_feed():
    assert {j["id"] for j in search(JOBS)} == {j["id"] for j in fresher_feed(JOBS)}


def test_fresher_only_false_includes_experienced():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))


def test_search_no_duplicates_and_does_not_mutate_input():
    before = [dict(j) for j in JOBS]
    r = search(JOBS, fresher_only=False)
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in r]
    assert len(keys) == len(set(keys))
    assert JOBS == before


def test_empty_filters_and_no_match():
    assert search(JOBS, city="", role_contains="  ") == search(JOBS)
    assert search(JOBS, role_contains="zzzz") == []
    assert search([]) == []


def test_http_endpoint():
    c = app.test_client()
    r = c.get("/jobs?city=Pune&q=analyst")
    assert r.status_code == 200
    data = r.get_json()
    assert data["count"] == len(data["jobs"])
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data["jobs"])
    assert c.get("/jobs?city=Nowhere").get_json()["jobs"] == []


def test_openapi_spec_and_docs_page():
    c = app.test_client()
    spec = c.get("/openapi.json").get_json()
    assert spec["openapi"].startswith("3.")
    assert set(spec["paths"]) == {"/", "/jobs"}
    names = {p["name"] for p in spec["paths"]["/jobs"]["get"]["parameters"]}
    assert names == {"city", "q", "fresher_only"}
    page = c.get("/docs")
    assert page.status_code == 200 and b"/openapi.json" in page.data


def test_every_flask_route_is_documented():
    spec_paths = set(app.test_client().get("/openapi.json").get_json()["paths"])
    routes = {r.rule for r in app.url_map.iter_rules() if r.endpoint not in ("static", "docs", "openapi")}
    assert routes == spec_paths
