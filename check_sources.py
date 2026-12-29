# verifie que chaque source repond (a lancer chez toi avec internet)
import requests

import config


def tester(nom, url, params=None):
    try:
        r = requests.get(url, headers=config.HEADERS, params=params, timeout=config.TIMEOUT)
        print("%-4s %s  (%s)" % ("OK" if r.ok else "KO", nom, r.status_code))
    except Exception as e:
        print("KO   %s  (%s)" % (nom, e))


for s in config.GITHUB_REPOS:
    tester("github " + s["repo"], "https://api.github.com/repos/%s/releases" % s["repo"])
for f in config.RSS_FEEDS:
    for u in f["urls"]:
        tester("rss " + u, u)
tester("arxiv", config.ARXIV_URL, {"search_query": 'all:"graph database"', "max_results": 1})
for p in config.WEB_PAGES:
    tester("web " + p["url"], p["url"])
