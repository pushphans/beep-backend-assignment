# Assignment notes
- Experience parsing used the upper bound of ranges such as `0–2 yrs`. It now uses the minimum.
- City aliases and duplicate keys were case-sensitive. Lookups and comparisons now normalize casing.
- Senior duplicates could hide eligible fresher listings. The fresher feed now filters before deduplicating.
- Added search with city, title, and experience filters, sorted newest first.
- Replaced the custom HTTP handler with FastAPI and added a Render Blueprint.
- Kept the original tests and added separate search and API coverage.
