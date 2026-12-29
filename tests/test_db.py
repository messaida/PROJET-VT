import pytest

import db


@pytest.fixture(autouse=True)
def base_temporaire(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "test.db"))
    db.init_db()


def item(url, **kw):
    d = {"url": url, "title": "titre " + url, "techno": "Neo4j", "type": "article",
         "published_at": "2026-12-01T10:00:00", "category": "graph_ai_rag"}
    d.update(kw)
    return d


def test_insert_et_doublon():
    assert db.insert_item(item("a")) is True
    assert db.insert_item(item("a")) is False
    assert len(db.get_items()) == 1


def test_url_manquante():
    assert db.insert_item({"title": "sans url"}) is False


def test_filtres_et_recherche():
    db.insert_item(item("a", techno="Neo4j"))
    db.insert_item(item("b", techno="Memgraph", is_alert=1, title="GQL standard"))
    assert len(db.get_items(techno="Memgraph")) == 1
    assert len(db.get_items(alerts_only=True)) == 1
    assert len(db.get_items(search="gql")) == 1
    assert len(db.get_items(category="autre")) == 0


def test_ordre_recent_en_premier():
    db.insert_item(item("a", published_at="2026-01-01T00:00:00"))
    db.insert_item(item("b", published_at="2026-06-01T00:00:00"))
    assert db.get_items()[0]["url"] == "b"


def test_stats():
    db.insert_item(item("a", published_at="2026-11-02T00:00:00"))
    db.insert_item(item("b", published_at="2026-12-02T00:00:00", is_alert=1))
    s = db.get_stats()
    assert s["total"] == 2
    assert s["alertes"] == 1
    assert s["par_mois"] == {"2026-11": 1, "2026-12": 1}
    assert s["par_techno"]["Neo4j"] == 2


def test_alertes_depuis():
    db.insert_item(item("a", is_alert=1, collected_at="2026-12-01T00:00:00"))
    db.insert_item(item("b", is_alert=1, collected_at="2026-12-20T00:00:00"))
    db.insert_item(item("c", is_alert=0, collected_at="2026-12-25T00:00:00"))
    res = db.get_alerts_since("2026-12-10T00:00:00")
    assert [r["url"] for r in res] == ["b"]
