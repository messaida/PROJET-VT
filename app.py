import json
import os

from flask import Flask, Response, render_template, request

import db
import notifier
import report

app = Flask(__name__)

DOSSIER = os.path.dirname(os.path.abspath(__file__))
TECHNOS = ["Neo4j", "Memgraph", "Neptune", "TigerGraph", "GraphX", "PyG", "GQL", "Autre"]
CATEGORIES = report.CATEGORIES
TYPES = {"release": "Release", "article": "Article", "paper": "Papier"}

db.init_db()


@app.context_processor
def variables_communes():
    return {"TECHNOS": TECHNOS, "CATEGORIES": CATEGORIES, "TYPES": TYPES}


@app.template_filter("lien")
def lien_sur(url):
    # on accepte seulement les liens web (pas de javascript:)
    if url and url.startswith(("http://", "https://")):
        return url
    return "#"


@app.route("/")
def accueil():
    stats = db.get_stats()
    return render_template("index.html", stats=stats, items=db.get_items(limit=6))


@app.route("/veille")
def veille():
    # on récupère les filtres depuis l'url
    filtres = {nom: request.args.get(nom, "").strip()
               for nom in ["q", "techno", "categorie", "type", "debut", "fin"]}
    items = db.get_items(
        techno=filtres["techno"] or None,
        category=filtres["categorie"] or None,
        type=filtres["type"] or None,
        limit=10000,
    )
    # chaque mot doit apparaître quelque part
    for mot in filtres["q"].lower().split():
        items = [i for i in items
                 if mot in f"{i['title']} {i['summary']} {i['content']}".lower()]
    # get_items ne gère pas les dates, on filtre ici
    if filtres["debut"]:
        items = [i for i in items if (i["published_at"] or "")[:10] >= filtres["debut"]]
    if filtres["fin"]:
        items = [i for i in items if i["published_at"] and i["published_at"][:10] <= filtres["fin"]]
    return render_template("veille.html", items=items[:100], total=len(items), filtres=filtres)


@app.route("/alertes")
def alertes():
    return render_template("alertes.html", items=db.get_items(alerts_only=True))


@app.route("/comparatif")
def comparatif():
    chemin = os.path.join(DOSSIER, "data", "tech_matrix.json")
    with open(chemin, encoding="utf-8") as f:
        matrice = json.load(f)
    return render_template("comparatif.html", m=matrice)


@app.route("/rapport")
def rapport():
    return report.generer()


@app.route("/rapport/telecharger")
def telecharger_rapport():
    entetes = {"Content-Disposition": "attachment; filename=rapport_veille.html"}
    return Response(report.generer(telechargement=True), mimetype="text/html", headers=entetes)


@app.route("/refresh", methods=["POST"])
def refresh():
    try:
        import run_pipeline
        resultat = run_pipeline.run()
    except Exception as e:
        app.logger.exception("erreur pipeline")
        return render_template("refresh.html", resultat=None, erreur=str(e)), 500
    return render_template("refresh.html", resultat=resultat, erreur=None)


if __name__ == "__main__":
    notifier.planifier()
    app.run(port=int(os.environ.get("PORT", 5000)))
