# GraphWatch

Outil de veille technologique sur les Graph Databases et le Graph Analytics (Neo4j, Memgraph, Neptune, TigerGraph, GraphX, PyG, GQL, Cypher).

Chaîne : collecte, filtrage, analyse, stockage SQLite, diffusion (web, mail, rapport).

## Prérequis

- Python 3.10 ou plus
- pip
- une connexion internet (collecte, envoi des mails, graphiques Chart.js)

## Installation

```bash
cd PROJET-VT
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

```bash
cp .env.example .env            # Windows : copy .env.example .env
```

| Variable | Rôle |
|---|---|
| SMTP_HOST, SMTP_PORT | serveur d'envoi (Gmail par défaut, port 587) |
| SMTP_USER, SMTP_PASSWORD | compte d'envoi (avec Gmail : un mot de passe d'application) |
| ALERT_TO | destinataire des alertes |
| SCHEDULER | 0 pour désactiver la collecte automatique |

Sans SMTP_USER, SMTP_PASSWORD et ALERT_TO, les mails s'affichent dans la console (dry-run). Le fichier `.env` ne doit pas être versionné.

## Lancement

```bash
python run_pipeline.py  # remplit la base
python seed_demo.py     # ou bien : fausses données pour essayer l'interface
python app.py           # http://127.0.0.1:5000
```

Autres commandes :

```bash
python notifier.py              # envoie les alertes des dernières 24 h
python notifier.py --collecte   # collecte puis envoie les nouvelles alertes
python report.py                # écrit rapport_veille.html
python -m pytest -q             # tests
```

Le port se change avec la variable `PORT`.

## Utilisation des pages

| Page | Contenu |
|---|---|
| `/` | totaux, graphiques (techno, catégorie, mois), derniers items |
| `/veille` | recherche par mots-clés (tous les mots doivent apparaître, 10 000 items les plus récents), techno, catégorie, type, période |
| `/alertes` | items marqués comme alertes (100 plus récents) |
| `/comparatif` | matrice des 6 technologies et encart GQL / Cypher, modifiable dans `data/tech_matrix.json` |
| `/rapport` | synthèse, alertes, meilleurs items par catégorie, tendances, téléchargement HTML |
| bouton Actualiser | lance la collecte et affiche les compteurs |

La collecte automatique tourne toutes les 6 h tant que `python app.py` est lancé (première exécution 6 h après le démarrage).

## Partie collecte

`config.py`, `db.py`, `run_pipeline.py`, `check_sources.py`, `collector/`, `processing/` et `data/sample/` forment la partie 1 (voir `rapport_partie1.md`). `GITHUB_TOKEN` dans `.env` n'est lu que par l'application et `notifier.py` ; pour `python run_pipeline.py`, le définir comme variable d'environnement.

```bash
python check_sources.py            # vérifie que les sources répondent
python run_pipeline.py             # collecte réelle
python run_pipeline.py --offline   # avec les données d'exemple
```

Avant la première vraie collecte, supprimer `data/graphwatch.db` s'il contient des données de démo.

Sans réseau (ou si aucune source ne répond), la collecte ajoute les données d'exemple dans la base. La page d'actualisation le signale.

Les dates sont enregistrées en heure locale.

## Déploiement

**Local (par défaut)** : les commandes ci-dessus.

**Render** : créer un Web Service à partir du dépôt, commande de build `pip install -r requirements.txt gunicorn`, commande de démarrage `gunicorn app:app`, variables SMTP dans les paramètres. Avec gunicorn le planificateur ne démarre pas. Le disque de l'offre gratuite n'est pas persistant : la base SQLite peut être effacée à chaque redémarrage.

**PythonAnywhere** : envoyer le code, créer une application web Flask, et dans le fichier WSGI ajouter le dossier au `sys.path` puis `from app import app as application`. Pour la collecte régulière, utiliser une tâche planifiée `python notifier.py --collecte` si l'offre le permet. Les offres gratuites limitent les sites externes et le SMTP : à vérifier.

## Limites

- pas d'authentification ni de protection CSRF : à ne pas exposer tel quel sur internet
- recherche simple par sous-chaîne, sans gestion des accents ni des synonymes
- `/veille` affiche 100 résultats au maximum, sans pagination
- le rapport porte sur les 10 000 items les plus récents
- si un envoi de mail échoue, il n'est pas réessayé automatiquement
- la qualité des catégories, scores et alertes dépend de la partie analyse
- la matrice comparative est mise à jour à la main
