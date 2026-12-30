import os
from datetime import datetime, timedelta

from jinja2 import Environment, FileSystemLoader, select_autoescape

import db

DOSSIER = os.path.dirname(os.path.abspath(__file__))
CATEGORIES = {
    "langages_requetes": "Langages de requêtes",
    "graph_ai_rag": "Graph AI / RAG",
    "performance_scalabilite": "Performance et scalabilité",
    "mises_a_jour": "Mises à jour",
    "autre": "Autre",
}


def tendances(items):
    # compare les 30 derniers jours aux 30 jours d'avant
    maintenant = datetime.now()
    j30 = (maintenant - timedelta(days=30)).strftime("%Y-%m-%d")
    j60 = (maintenant - timedelta(days=60)).strftime("%Y-%m-%d")
    compte = {}
    for i in items:
        date = (i["published_at"] or "")[:10]
        if date < j60:
            continue
        ligne = compte.setdefault(i["techno"], {"recent": 0, "avant": 0})
        ligne["recent" if date >= j30 else "avant"] += 1
    return sorted(compte.items(), key=lambda x: x[1]["recent"], reverse=True)


def generer(telechargement=False):
    items = db.get_items(limit=10000)
    tops = {}
    for code, nom in CATEGORIES.items():
        groupe = [i for i in items if i["category"] == code]
        groupe.sort(key=lambda i: i["score"] or 0, reverse=True)
        tops[nom] = groupe[:3]

    env = Environment(loader=FileSystemLoader(os.path.join(DOSSIER, "templates")),
                      autoescape=select_autoescape(["html"]))
    return env.get_template("rapport.html").render(
        date=datetime.now().strftime("%d/%m/%Y à %H:%M"),
        stats=db.get_stats(),
        alertes=db.get_items(alerts_only=True, limit=15),
        tops=tops,
        tendances=tendances(items),
        telechargement=telechargement,
    )


if __name__ == "__main__":
    db.init_db()
    with open("rapport_veille.html", "w", encoding="utf-8") as f:
        f.write(generer(telechargement=True))
    print("Rapport écrit dans rapport_veille.html")
