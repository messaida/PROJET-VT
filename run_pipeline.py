import glob
import json
import os
import sys
from datetime import datetime, timedelta

import config
from collector import arxiv_collector, github_collector, rss_collector, web_collector
from collector.utils import nouvel_item
from db import init_db, insert_item
from processing.analyzer import analyser, tendances
from processing.filter import filtrer

COLLECTEURS = [
    ("GitHub", github_collector.collecter),
    ("RSS", rss_collector.collecter),
    ("arXiv", arxiv_collector.collecter),
    ("Web", web_collector.collecter),
]


def collecter_tout():
    items = []
    for nom, fonction in COLLECTEURS:
        try:
            lot = fonction()
        except Exception as e:
            print("%s : erreur (%s)" % (nom, e))
            lot = []
        print("%s : %d items" % (nom, len(lot)))
        items += lot
    return items


def charger_exemples():
    # donnees de demo pour quand il n'y a pas de reseau
    items = []
    for chemin in sorted(glob.glob(os.path.join(config.SAMPLE_DIR, "exemples_*.json"))):
        with open(chemin, encoding="utf-8") as f:
            for d in json.load(f):
                date = datetime.now() - timedelta(days=d.get("jours_avant", 0))
                it = nouvel_item(d["source"], d["type"], d["title"], d["url"],
                                 date.isoformat(timespec="seconds"), d.get("content", ""),
                                 d.get("techno", "Autre"))
                if "prerelease" in d:
                    it["prerelease"] = d["prerelease"]
                items.append(it)
    return items


def run(hors_ligne=False):
    init_db()
    mode = "en ligne"
    if hors_ligne:
        items = charger_exemples()
        mode = "hors-ligne"
    else:
        items = collecter_tout()
        if not items:
            print("rien collecte : on passe en mode hors-ligne")
            items = charger_exemples()
            mode = "hors-ligne"

    collectes = len(items)
    gardes = analyser(filtrer(items))

    nouveaux = 0
    alertes = 0
    for it in gardes:
        if insert_item(it):
            nouveaux += 1
            alertes += it["is_alert"]

    return {"collectes": collectes, "gardes": len(gardes), "nouveaux": nouveaux,
            "alertes": alertes, "mode": mode, "tendances": tendances(gardes)}


if __name__ == "__main__":
    res = run(hors_ligne="--offline" in sys.argv)
    print("\nmode : %s" % res["mode"])
    print("collectes : %d | gardes : %d | nouveaux : %d | alertes : %d" % (
        res["collectes"], res["gardes"], res["nouveaux"], res["alertes"]))
    for mois, mots in sorted(res["tendances"].items()):
        print(mois, ", ".join("%s (%d)" % m for m in mots))
