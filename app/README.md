Build: `python3 -I app/build_db.py` (reads the LIS files under data/samples and the topics in data/axes/energy/final; writes app/trackva.db and the token block in app/static/style.css).
Test: `python3 -I app/test_app.py`
Run: `python3 -I app/server.py 8000`, then open http://127.0.0.1:8000/
