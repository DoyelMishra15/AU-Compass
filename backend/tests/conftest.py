import os
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["ADMIN_API_TOKEN"] = "test-admin-token"
os.environ["CRAWL_SCHEDULER_ENABLED"] = "false"
os.environ["ALLOWED_HOSTS"] = ""
os.environ["DEMO_SEED_ENABLED"] = "true"
os.environ["EMBEDDING_PROVIDER"] = "hashing"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db import engine
from app.models import Base

@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)
