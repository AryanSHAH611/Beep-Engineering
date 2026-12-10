# Notes
- Broke: `min_years` took the LAST number ("0-2 yrs" -> 2, "1-3 years" -> 3), so most freshers were dropped. `normalize_city` looked up aliases case-sensitively ("bangalore" ok, "Bangalore" not). `dedupe` compared raw strings, so "DATA ANALYST"/"pune" and `?utm_source` copies slipped through.
- Changed: `min_years` now uses the first number. City alias lookup is case-insensitive and whitespace-tolerant. `dedupe` key = casefolded company + title + normalized city (url ignored, first listing wins).
- Added: `search(jobs, city, role_contains, fresher_only=True)` in `jobfeed/feed.py` (newest first, ties by id) and `app.py` (stdlib server, `GET /jobs?city=Pune&q=analyst`, plus `fresher=false`). New tests in `tests/test_search.py`; original tests untouched.
- Judgment call: dedupe uses the normalized city, so Gurgaon/Gurugram copies merge (231 unique of 325 vs 249 with raw city). Alias "navi mumbai" -> "Mumbai" is from the starter and also merges those; I left it.
- Threw away: a Flask version (extra dependency for nothing) and merging duplicates by URL (utm params make that unreliable).
- Not done: frontend track skipped (chose backend). Not deployed. Only tested locally (8 tests pass). Not pushed to GitHub, and no live URL.
