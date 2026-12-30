# GraphWatch, partie 2 : interface, diffusion et documentation

## 1. Analyse des besoins

Le but est de suivre l'actualité des bases et de l'analytique de graphes sans consulter chaque source à la main.

| Etape de la veille | Dans GraphWatch | Automatisé ? |
|---|---|---|
| Définir le périmètre (technos, sources) | choix de l'équipe | non |
| Collecter | `collector/` | oui |
| Filtrer | `processing/` | oui |
| Analyser (résumé, catégorie, score, alerte) | `processing/` | oui, à contrôler |
| Stocker | SQLite | oui |
| Diffuser | web, mail, rapport | oui |
| Comparer les technologies | matrice JSON | non, saisie manuelle |
| Interpréter et décider | lecteur | non |

Besoins de l'utilisateur : voir l'état de la veille d'un coup d'oeil, retrouver une information par critères, être prévenu des événements importants, comparer les outils, partager un bilan.

## 2. Choix des technologies

| Choix | Raison |
|---|---|
| Python 3 | même langage pour la collecte et l'interface |
| Flask | léger, suffisant pour quelques pages |
| SQLite | un seul fichier, pas de serveur à installer |
| Jinja2 | intégré à Flask, échappe le HTML par défaut |
| Chart.js (CDN) | graphiques simples sans étape de build |
| CSS écrit à la main | petit volume, pas besoin d'un framework |
| smtplib | dans la bibliothèque standard |
| APScheduler | tâche périodique sans configurer cron |
| pytest | tests courts, avec le client de test Flask |

## 3. Conception de l'interface

Un menu commun donne accès à cinq pages : tableau de bord, veille, alertes, comparatif, rapport. Le bouton Actualiser est visible partout.

- le tableau de bord va du général (totaux) au détail (graphiques puis derniers items)
- chaque item est présenté de la même façon sur toutes les pages : titre, techno, catégorie, type, source, date, résumé
- les alertes ont une bordure rouge
- les filtres passent par l'URL, une recherche peut donc être partagée ou mise en favori
- sur petit écran, le menu passe à la ligne, les graphiques s'empilent et le tableau comparatif défile

## 4. Diffusion

- **Web** : consultation à la demande.
- **Mail** : liste des alertes en texte simple. Sans identifiants, le mail est affiché dans la console.
- **Rapport** : page HTML autonome téléchargeable, imprimable en PDF depuis le navigateur.
- **Planification** : toutes les 6 h, collecte puis envoi des seules nouvelles alertes, pour éviter les doublons.

## 5. Tests

Les tests utilisent une base temporaire et n'envoient aucun mail réel.

| Type | Fichier | Ce qui est vérifié |
|---|---|---|
| Unitaires / routes | `test_routes.py` | pages avec et sans données, filtres, téléchargement, actualisation et son erreur |
| Unitaires | `test_notifier.py` | dry-run, aucune alerte, envoi avec un faux serveur SMTP |
| Fonctionnels | `test_scenarios.py` | collecte simulée, consultation, alerte ; pas de doublon ; recherche ; pipeline réel hors-ligne |

Résultat sur le projet complet : 59 tests réussis (38 pour la partie 1, 21 pour la partie 2).

Limites des tests : pas de test automatique du rendu dans un navigateur, ni d'envoi vers un vrai serveur mail.

## 6. Retour des utilisateurs

Protocole : la personne utilise l'outil 5 minutes (trouver les alertes, chercher les articles sur Neo4j, télécharger le rapport), puis note de 1 (pas du tout) à 5 (tout à fait).

1. J'ai compris rapidement à quoi sert le tableau de bord.
2. J'ai trouvé facilement une information avec les filtres.
3. Les résumés et les alertes m'aident à repérer l'essentiel.
4. Le comparatif est clair et utile.
5. Qu'est-ce que vous amélioreriez en premier ? (réponse libre)

| Question | Testeur 1 | Testeur 2 | Testeur 3 | Moyenne |
|---|---|---|---|---|
| Q1 | | | | |
| Q2 | | | | |
| Q3 | | | | |
| Q4 | | | | |
| Q5 (commentaire) | | | | - |

Analyse des retours : à compléter après les tests.

Modifications faites suite aux retours : à compléter.

## 7. Déploiement

La solution retenue est le serveur local (`python app.py`), suffisant pour la démonstration. Render et PythonAnywhere sont des options décrites dans le README, qui n'ont pas été testées. Pour une mise en ligne réelle il faudrait ajouter une authentification, un serveur WSGI, un stockage persistant et une tâche planifiée séparée.
