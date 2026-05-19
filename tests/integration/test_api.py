# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

from fastapi.testclient import TestClient

from clauseforge.api.main import app
from clauseforge.storage.models import init_db

init_db()
client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "ClauseForge" in response.json()["message"]


def test_list_contracts():
    response = client.get("/contracts/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
