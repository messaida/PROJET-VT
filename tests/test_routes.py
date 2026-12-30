import sys
import types

import pytest


@pytest.mark.parametrize("url", ["/", "/veille", "/alertes", "/comparatif", "/rapport"])
def test_pages(client, donnees, url):
    assert client.get(url).status_code == 200


@pytest.mark.parametrize("url", ["/", "/veille", "/alertes", "/rapport"])
def test_base_vide(client, url):
    assert client.get(url).status_code == 200


def test_filtre_techno(client, donnees):
    page = client.get("/veille?techno=Neo4j").get_data(as_text=True)
    assert "[DEMO] Neo4j" in page
    assert "[DEMO] Memgraph" not in page


def test_filtre_periode(client, donnees):
    page = client.get("/veille?debut=2100-01-01").get_data(as_text=True)
    assert "0 résultat(s)" in page


def test_telechargement(client, donnees):
    rep = client.get("/rapport/telecharger")
    assert rep.status_code == 200
    assert "attachment" in rep.headers["Content-Disposition"]


def test_refresh(client, monkeypatch):
    faux = types.SimpleNamespace(run=lambda: {"collectes": 5, "gardes": 3, "nouveaux": 2, "alertes": 1, "mode": "hors-ligne",
                                              "tendances": {"2026-12": [("graph", 4)]}})
    monkeypatch.setitem(sys.modules, "run_pipeline", faux)
    rep = client.post("/refresh")
    assert rep.status_code == 200
    page = rep.get_data(as_text=True)
    assert "Nouveaux" in page
    assert "Mode hors-ligne" in page
    assert "graph (4)" in page


def test_refresh_erreur(client, monkeypatch):
    def plante():
        raise RuntimeError("pas de réseau")
    monkeypatch.setitem(sys.modules, "run_pipeline", types.SimpleNamespace(run=plante))
    assert client.post("/refresh").status_code == 500
    assert client.get("/refresh").status_code == 405
