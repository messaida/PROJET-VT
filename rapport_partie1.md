# Rapport – Partie 1 : collecte, filtrage et analyse

## 1. Objectif

Cette partie correspond aux trois premières étapes du cycle de veille pour le sujet 7 (Graph Databases et Graph Analytics) : collecter l'information, la filtrer, puis l'analyser. Le résultat est stocké dans une base SQLite que l'interface web (partie 2) vient lire.

## 2. Sources choisies

| Source | Type de contenu | Pourquoi |
|---|---|---|
| API GitHub (releases) | versions de Neo4j, Memgraph, PyTorch Geometric, Spark (GraphX), TigerGraph, JanusGraph, Apache AGE, NetworkX, DGL | donne directement les mises à jour majeures, avec date et notes de version |
| Flux RSS | blogs de Neo4j, Memgraph, TigerGraph et AWS Database (pour Neptune) | annonces officielles, cas d'usage, articles sur Graph AI et RAG |
| API arXiv | articles de recherche | suit la recherche sur GQL, les knowledge graphs, le RAG et les graph neural networks |
| Scraping (BeautifulSoup) | pages de notes de version et page du standard GQL, sans flux RSS | complète les sources qui n'ont pas d'API ni de flux |

Ces sources sont officielles et gratuites. Chacune correspond à une des quatre fonctionnalités du sujet : langages de requêtes (GQL, Cypher), Graph AI / RAG, performance et scalabilité, alertes sur les mises à jour.

## 3. Méthode de collecte

Chaque collecteur renvoie une liste d'éléments au même format (source, type, techno, titre, url, date, contenu).

- **GitHub** : appel de l'API des releases, avec un token optionnel (variable `GITHUB_TOKEN`) pour passer de 60 à 5000 requêtes par heure. Les brouillons sont ignorés et l'information « pre-release » est conservée.
- **RSS** : lecture avec `feedparser`. Chaque blog a plusieurs URL possibles, on utilise la première qui répond.
- **arXiv** : requêtes sur l'API officielle, avec une pause de 3 secondes entre deux appels comme le demande arXiv.
- **Web** : `requests` et BeautifulSoup. On garde les liens à texte assez long (les liens de menu sont ignorés) et on récupère la date d'une balise `<time>` quand elle existe.

Chaque source est protégée par un `try/except` et un timeout de 10 secondes. Si une source tombe en panne, le pipeline continue avec les autres. Si rien n'est collecté (pas de réseau), le pipeline passe en mode hors-ligne avec des données d'exemple (`data/sample`), ce qui permet de toujours faire la démonstration.

## 4. Filtrage

1. **Doublons** : suppression des éléments qui ont la même URL ou le même titre.
2. **Détection de la techno** : recherche de mots-clés (Neo4j, Memgraph, Neptune, etc.). Les mots courts comme `gql` sont cherchés en mot entier, pour ne pas confondre avec GraphQL.
3. **Score de pertinence** : 3 points si une techno est détectée, puis 2 points par mot-clé trouvé dans le titre et 1 point par mot-clé trouvé dans le texte. Un élément sous le seuil de 3 est supprimé. Les releases des dépôts suivis sont toujours gardées.
4. **Catégorie** : un classifieur scikit-learn (TF-IDF + régression logistique) entraîné sur un petit jeu de 48 exemples étiquetés. Si sa confiance est trop faible, ou s'il est indisponible, on utilise les mots-clés. Les releases vont toujours dans `mises_a_jour`.

## 5. Analyse

- **Résumé automatique** : résumé extractif. On calcule la fréquence des mots (sans les mots vides anglais et français), on note chaque phrase par la fréquence moyenne de ses mots, et on garde les 2 meilleures dans l'ordre du texte.
- **Tendances** : avec pandas, les mots les plus fréquents par mois.
- **Alertes** : une alerte est créée pour une release stable (pas une pre-release), ou pour un article ou un papier dont le titre contient GQL. L'alerte doit être récente (moins de 180 jours).

## 6. Tests

34 tests pytest : base de données, filtrage, classifieur, analyse, collecteurs (réponses HTTP simulées, sources en panne, flux RSS de secours, scraping sur un HTML d'exemple) et pipeline complet en mode hors-ligne.

## 7. Résultats observés

À compléter avec les chiffres d'une exécution réelle (`python run_pipeline.py`) : nombre d'éléments collectés par source, gardés, nouveaux, alertes.

## 8. Limites

- Le filtrage par mots-clés rate les articles qui parlent du sujet avec d'autres mots, et le classifieur est entraîné sur peu d'exemples.
- Le résumé extractif ne reformule pas : il recopie des phrases du texte.
- Le scraping dépend de la structure des pages, qui peut changer. Il ne sert qu'en complément.
- Les releases du dépôt Spark concernent tout Spark et pas seulement GraphX.
- Les flux RSS et les pages peuvent changer d'URL : le script `check_sources.py` permet de vérifier rapidement ce qui répond.
- Pas de traduction : les sources sont majoritairement en anglais.
