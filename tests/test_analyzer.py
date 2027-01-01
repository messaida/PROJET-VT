from datetime import datetime, timedelta

from processing import analyzer as a


def date(jours):
    return (datetime.now() - timedelta(days=jours)).isoformat(timespec="seconds")


def test_resume_court_texte():
    texte = "Une seule phrase assez longue pour etre gardee dans le resume."
    assert a.resumer(texte) == texte


def test_resume_garde_nb_phrases():
    texte = ("Les bases de graphes stockent les relations. "
             "Les bases de graphes sont rapides pour les relations. "
             "Il fait beau aujourd'hui dans la ville. "
             "Les relations entre les noeuds sont stockees directement. ")
    res = a.resumer(texte, nb=2)
    assert "beau" not in res
    assert len(res) <= 400


def test_resume_vide():
    assert a.resumer("") == ""


def test_alerte_release_stable():
    assert a.est_alerte({"type": "release", "published_at": date(5)}) == 1


def test_pas_alerte_prerelease():
    assert a.est_alerte({"type": "release", "prerelease": True, "published_at": date(5)}) == 0


def test_alerte_gql_dans_titre():
    assert a.est_alerte({"type": "paper", "title": "About GQL semantics", "published_at": date(5)}) == 1
    assert a.est_alerte({"type": "paper", "title": "About GraphQL", "published_at": date(5)}) == 0


def test_pas_alerte_trop_ancienne():
    assert a.est_alerte({"type": "release", "published_at": date(400)}) == 0


def test_tendances():
    items = [
        {"published_at": "2026-11-03T00:00:00", "title": "benchmark benchmark memgraph", "summary": ""},
        {"published_at": "2026-12-03T00:00:00", "title": "cypher", "summary": "cypher gql"},
    ]
    t = a.tendances(items)
    assert t["2026-11"][0] == ("benchmark", 2)
    assert t["2026-12"][0] == ("cypher", 2)


def test_tendances_vide():
    assert a.tendances([]) == {}


def test_analyser_remplit_resume_et_alerte():
    items = [{"type": "release", "title": "x", "content": "", "published_at": date(1)}]
    res = a.analyser(items)
    assert res[0]["summary"] == "x"
    assert res[0]["is_alert"] == 1


def test_tendances_ignore_sans_date():
    items = [{"published_at": "2026-12-03T00:00:00", "title": "cypher", "summary": "",
              "date_inconnue": True}]
    assert a.tendances(items) == {}


def test_pas_alerte_si_date_inconnue():
    assert a.est_alerte({"type": "article", "title": "GQL standard", "published_at": date(0),
                         "date_inconnue": True}) == 0
