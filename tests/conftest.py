import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# base jetable dès l'import, pour ne pas toucher la vraie
import db

db.DB_PATH = os.path.join(tempfile.mkdtemp(), "import.db")

import seed_demo
from app import app


@pytest.fixture(autouse=True)
def base_test(tmp_path, monkeypatch):
    # sans DB_PATH on écrirait dans la vraie base, donc on arrête
    assert hasattr(db, "DB_PATH"), "db.py doit avoir une variable DB_PATH"
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    # aucun vrai mail pendant les tests
    for nom in ["SMTP_USER", "SMTP_PASSWORD", "ALERT_TO"]:
        monkeypatch.delenv(nom, raising=False)
    db.init_db()


@pytest.fixture
def donnees():
    for item in seed_demo.creer_items():
        db.insert_item(item)


@pytest.fixture
def client():
    app.config["TESTING"] = True
    return app.test_client()
