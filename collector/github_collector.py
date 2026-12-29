import requests

import config
from collector.utils import nouvel_item


def collecter():
    headers = dict(config.HEADERS)
    headers["Accept"] = "application/vnd.github+json"
    if config.GITHUB_TOKEN:
        headers["Authorization"] = "Bearer " + config.GITHUB_TOKEN

    items = []
    for src in config.GITHUB_REPOS:
        repo = src["repo"]
        try:
            url = "https://api.github.com/repos/%s/releases" % repo
            r = requests.get(url, headers=headers, params={"per_page": config.NB_RELEASES},
                             timeout=config.TIMEOUT)
            r.raise_for_status()
            for rel in r.json():
                # on saute les brouillons
                if rel.get("draft"):
                    continue
                nom = rel.get("name") or rel.get("tag_name") or ""
                item = nouvel_item(
                    source="GitHub " + repo,
                    type="release",
                    title="%s %s" % (repo, nom),
                    url=rel.get("html_url"),
                    published_at=rel.get("published_at"),
                    content=rel.get("body") or "",
                    techno=src["techno"],
                )
                # on garde l'info pre-release pour la regle d'alerte
                item["prerelease"] = bool(rel.get("prerelease"))
                items.append(item)
        except Exception as e:
            print("github %s : erreur (%s)" % (repo, e))
    return items
