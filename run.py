#!/usr/bin/env python3
"""
run.py — Start the FastAPI backend for Enterprise HR AI.

Usage (from project root):
    py -3.13 run.py

Equivalent to:
    py -3.13 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
"""
import sys
import os

# Ensure the project root is on sys.path
ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[os.path.join(ROOT, "app")],
        log_level="info",
    )
