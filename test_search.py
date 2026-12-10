import json, threading, urllib.request
from jobfeed.feed import load, search, fresher_feed
import app

JOBS = load("data/jobs.json")


def test_newest_first_and_fresher_only():
    r = search(JOBS)
    assert r and all(r[i]["posted_on"] >= r[i + 1]["posted_on"] for i in range(len(r) - 1))
    assert len(r) == len(fresher_feed(JOBS))


def test_city_and_role_filters_ignore_case_and_alias():
    r = search(JOBS, city="bangalore", role_contains="ANALYST")
    assert r and all(j["city"] == "Bengaluru" and "analyst" in j["title"].lower() for j in r)


def test_fresher_only_false_returns_more():
    assert len(search(JOBS, fresher_only=False)) > len(search(JOBS))


def test_no_duplicates_after_cleaning():
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in search(JOBS, fresher_only=False)]
    assert len(keys) == len(set(keys))


def test_http_endpoint():
    srv = app.make_server(0)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        port = srv.server_address[1]
        data = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/jobs?city=Pune&q=analyst"))
        assert data == search(JOBS, city="Pune", role_contains="analyst")
    finally:
        srv.shutdown()
