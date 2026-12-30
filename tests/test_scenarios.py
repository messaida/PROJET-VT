# scénarios de bout en bout avec un pipeline hors-ligne
import sys
import types
from datetime import datetime, timezone

import pytest

import db
import notifier


def item_test():
    maintenant = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    return {
        "source": "test", "type": "release", "techno": "Neo4j",
        "title": "Version de test Neo4j", "url": "https://example.org/test",
        "published_at": maintenant, "content": "index vectoriel", "summary": "Ajout d'un index",
        "category": "mises_a_jour", "score": 0.9, "is_alert": 1, "collected_at": maintenant,
    }


@pytest.fixture
def pipeline(monkeypatch):
    def run():
        nouveau = db.insert_item(item_test())
        return {"collectes": 1, "gardes": 1, "nouveaux": int(nouveau), "alertes": int(nouveau)}
    monkeypatch.setitem(sys.modules, "run_pipeline", types.SimpleNamespace(run=run))


def test_collecte_consultation_alerte(client, pipeline, capsys):
    assert client.post("/refresh").status_code == 200
    for url in ["/", "/veille", "/alertes", "/rapport"]:
        assert "Version de test Neo4j" in client.get(url).get_data(as_text=True)
    assert notifier.envoyer_alertes() == "dry-run"
    assert "Version de test Neo4j" in capsys.readouterr().out


def test_double_collecte_sans_doublon(client, pipeline):
    client.post("/refresh")
    client.post("/refresh")
    assert db.get_stats()["total"] == 1


def test_recherche_apres_collecte(client, pipeline):
    client.post("/refresh")
    trouve = client.get("/veille?q=vectoriel&techno=Neo4j&type=release").get_data(as_text=True)
    assert "1 résultat(s)" in trouve
    absent = client.get("/veille?q=vectoriel&techno=PyG").get_data(as_text=True)
    assert "0 résultat(s)" in absent


def test_vrai_pipeline_hors_ligne(client):
    import run_pipeline
    res = run_pipeline.run(hors_ligne=True)
    assert res["mode"] == "hors-ligne"
    assert db.get_stats()["total"] == res["nouveaux"] > 0
    for url in ["/", "/veille", "/alertes", "/rapport"]:
        assert client.get(url).status_code == 200
