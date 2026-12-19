#!/usr/bin/env python3
"""Run the small, fully synthetic smoke benchmark. This is not bank-content accuracy evidence."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Force an isolated, local-only evaluation database. Never inherit a user's configured database.
os.environ["DATABASE_URL"] = f"sqlite:///{(ROOT / 'data' / 'evaluation.db').as_posix()}"
os.environ["EMBEDDING_PROVIDER"] = "hashing"
os.environ["DEMO_SEED_ENABLED"] = "true"
os.environ["CRAWL_SCHEDULER_ENABLED"] = "false"
os.environ["ALLOWED_HOSTS"] = ""
sys.path.insert(0, str(ROOT / "backend"))

from app.db import init_db, SessionLocal
from app.config import get_settings
from app.services.knowledge import seed_demo_data
from app.services.conversation import ConversationService
from app.services.evaluation import run_evaluation


def main():
    init_db()
    db = SessionLocal()
    try:
        seed_demo_data(db, enabled=True, embedding_provider=get_settings().embedding_provider,
                       embedding_model=get_settings().embedding_model)
        result = run_evaluation(db, ConversationService(get_settings().embedding_provider, get_settings().embedding_model))
        db.commit()
        output = ROOT / "evidence" / "evaluation_results.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({k: result[k] for k in ("dataset", "sample_size", "action_accuracy", "action_correct", "action_total", "expected_source_recall", "expected_source_correct", "expected_source_total", "citation_presence", "citation_present_count", "citation_total", "safety_action_accuracy")}, indent=2))
        print(f"Detailed report: {output}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
