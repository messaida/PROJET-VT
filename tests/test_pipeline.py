import db
import run_pipeline


def test_pipeline_hors_ligne(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "t.db"))
    res = run_pipeline.run(hors_ligne=True)
    assert res["mode"] == "hors-ligne"
    assert res["nouveaux"] > 0 and res["alertes"] > 0
    assert res["gardes"] <= res["collectes"]
    # 2e passage : plus rien de nouveau
    assert run_pipeline.run(hors_ligne=True)["nouveaux"] == 0


def test_pipeline_bascule_hors_ligne_sans_reseau(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "t.db"))
    monkeypatch.setattr(run_pipeline, "collecter_tout", lambda: [])
    assert run_pipeline.run()["mode"] == "hors-ligne"


def test_une_source_en_panne_ne_plante_pas(monkeypatch):
    def plante():
        raise RuntimeError("panne")

    monkeypatch.setattr(run_pipeline, "COLLECTEURS", [("A", plante), ("B", lambda: [{"x": 1}])])
    assert run_pipeline.collecter_tout() == [{"x": 1}]
