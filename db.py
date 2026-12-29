import os
import sqlite3
from datetime import datetime

# la base est dans data/graphwatch.db
DOSSIER = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(DOSSIER, "data", "graphwatch.db")

COLONNES = [
    "source", "type", "techno", "title", "url", "published_at",
    "content", "summary", "category", "score", "is_alert", "collected_at",
]


def connexion():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = connexion()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT,
            type TEXT,
            techno TEXT,
            title TEXT,
            url TEXT UNIQUE,
            published_at TEXT,
            content TEXT,
            summary TEXT,
            category TEXT,
            score REAL,
            is_alert INTEGER DEFAULT 0,
            collected_at TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def insert_item(item):
    # valeurs par defaut si un champ manque
    maintenant = datetime.now().isoformat(timespec="seconds")
    valeurs = {
        "source": item.get("source", ""),
        "type": item.get("type", "article"),
        "techno": item.get("techno", "Autre"),
        "title": item.get("title", ""),
        "url": item.get("url"),
        "published_at": item.get("published_at") or maintenant,
        "content": item.get("content", ""),
        "summary": item.get("summary", ""),
        "category": item.get("category", "autre"),
        "score": item.get("score", 0.0),
        "is_alert": 1 if item.get("is_alert") else 0,
        "collected_at": item.get("collected_at") or maintenant,
    }
    if not valeurs["url"]:
        return False

    conn = connexion()
    try:
        conn.execute(
            "INSERT INTO items (%s) VALUES (%s)"
            % (", ".join(COLONNES), ", ".join("?" for _ in COLONNES)),
            [valeurs[c] for c in COLONNES],
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # url deja presente
        return False
    finally:
        conn.close()


def get_items(techno=None, category=None, type=None, alerts_only=False,
              search=None, limit=100):
    requete = "SELECT * FROM items WHERE 1=1"
    params = []

    if techno:
        requete += " AND techno = ?"
        params.append(techno)
    if category:
        requete += " AND category = ?"
        params.append(category)
    if type:
        requete += " AND type = ?"
        params.append(type)
    if alerts_only:
        requete += " AND is_alert = 1"
    if search:
        requete += " AND (title LIKE ? OR content LIKE ? OR summary LIKE ?)"
        motif = "%" + search + "%"
        params += [motif, motif, motif]

    requete += " ORDER BY published_at DESC LIMIT ?"
    params.append(limit)

    conn = connexion()
    lignes = conn.execute(requete, params).fetchall()
    conn.close()
    return [dict(l) for l in lignes]


def compter(conn, colonne):
    lignes = conn.execute(
        "SELECT %s AS cle, COUNT(*) AS n FROM items GROUP BY %s" % (colonne, colonne)
    ).fetchall()
    return {l["cle"]: l["n"] for l in lignes}


def get_stats():
    conn = connexion()
    total = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    alertes = conn.execute("SELECT COUNT(*) FROM items WHERE is_alert = 1").fetchone()[0]
    par_techno = compter(conn, "techno")
    par_categorie = compter(conn, "category")

    # on garde juste annee-mois (ex : 2026-12)
    lignes = conn.execute(
        "SELECT substr(published_at, 1, 7) AS mois, COUNT(*) AS n "
        "FROM items GROUP BY mois ORDER BY mois"
    ).fetchall()
    par_mois = {l["mois"]: l["n"] for l in lignes}
    conn.close()

    return {
        "total": total,
        "alertes": alertes,
        "par_techno": par_techno,
        "par_categorie": par_categorie,
        "par_mois": par_mois,
    }


def get_alerts_since(iso_date):
    conn = connexion()
    lignes = conn.execute(
        "SELECT * FROM items WHERE is_alert = 1 AND collected_at >= ? "
        "ORDER BY published_at DESC",
        (iso_date,),
    ).fetchall()
    conn.close()
    return [dict(l) for l in lignes]


if __name__ == "__main__":
    init_db()
    print(get_stats())
