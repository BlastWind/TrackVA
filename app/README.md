Data (Python): `python3 -I app/build_db.py` reads the LIS files under data/samples and the topics in data/axes/energy/final; writes app/trackva.db, the page data in app/static/data/ and the token block in app/static/style.css. Check it with `python3 -I app/test_app.py`.
Server and page (TypeScript, in app/src): once, `cd app && npm install`. Then `npm test`, and `npm start` (or `npm start -- 8001` for another port); open http://127.0.0.1:8000/
The server only serves app/static and answers the address lookup. Which end a vote moved toward is worked out in the data build (app/export_json.py).
