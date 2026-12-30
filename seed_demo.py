# remplit la base avec de fausses données pour tester l'interface
import random
from datetime import datetime, timedelta

import db

TECHNOS = ["Neo4j", "Memgraph", "Neptune", "TigerGraph", "GraphX", "PyG", "GQL", "Autre"]

SUJETS = {
    "langages_requetes": "nouveautés sur les requêtes de graphe",
    "graph_ai_rag": "exemple de GraphRAG",
    "performance_scalabilite": "test de passage à l'échelle",
    "mises_a_jour": "nouvelle version",
    "autre": "retour d'expérience",
}

SOURCES = {"release": "GitHub (démo)", "article": "Blog (démo)", "paper": "arXiv (démo)"}


def creer_items(n=40):
    hasard = random.Random(42)
    maintenant = datetime.now()
    categories = list(SUJETS)
    types = list(SOURCES)
    items = []
    for i in range(n):
        techno = TECHNOS[i % len(TECHNOS)]
        categorie = categories[i % len(categories)]
        genre = types[i % len(types)]
        # les 4 premiers sont récents pour avoir des alertes du jour
        age = timedelta(hours=i * 3 + 1) if i < 4 else timedelta(days=hasard.randint(2, 180))
        date = (maintenant - age).strftime("%Y-%m-%dT%H:%M:%S")
        alerte = 1 if i < 3 or i % 9 == 0 else 0
        items.append({
            "source": SOURCES[genre],
            "type": genre,
            "techno": techno,
            "title": f"[DEMO] {techno} : {SUJETS[categorie]} #{i + 1}",
            "url": f"https://example.org/demo/{i + 1}",
            "published_at": date,
            "content": f"Contenu fictif sur {techno} ({SUJETS[categorie]}).",
            "summary": f"Résumé fictif : {SUJETS[categorie]} autour de {techno}.",
            "category": categorie,
            "score": round(hasard.uniform(0.3, 1.0), 2),
            "is_alert": alerte,
            "collected_at": date,
        })
    return items


if __name__ == "__main__":
    db.init_db()
    ajoutes = sum(db.insert_item(item) for item in creer_items())
    print(f"{ajoutes} items de démo ajoutés")
