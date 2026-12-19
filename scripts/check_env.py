#!/usr/bin/env python3
import importlib
import platform
import sys

modules = ["fastapi", "uvicorn", "sqlalchemy", "pydantic_settings", "httpx", "bs4", "fitz", "multipart"]
print("Python:", platform.python_version())
print("Required runtime modules:")
missing = []
for name in modules:
    try:
        mod = importlib.import_module(name)
        print(f"  OK  {name}")
    except Exception as exc:
        missing.append(name)
        print(f"  MISSING {name}: {type(exc).__name__}")
try:
    import pgvector  # noqa: F401
    print("  OK  pgvector (optional Postgres vector column)")
except ImportError:
    print("  INFO pgvector Python package not installed; SQLite local mode remains available")
if sys.version_info < (3, 11):
    missing.append("Python 3.11+")
raise SystemExit(1 if missing else 0)
