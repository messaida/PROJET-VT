import feedparser
import requests

import config
from collector.utils import nettoyer_html, nouvel_item, struct_en_iso


def lire_flux(urls):
    # on essaie chaque url jusqu'a en trouver une qui marche
    for url in urls:
        try:
            r = requests.get(url, headers=config.HEADERS, timeout=config.TIMEOUT)
            r.raise_for_status()
            flux = feedparser.parse(r.content)
            if flux.entries:
                return flux
        except Exception as e:
            print("rss %s : erreur (%s)" % (url, e))
    return None


def collecter():
    items = []
    for feed in config.RSS_FEEDS:
        flux = lire_flux(feed["urls"])
        if flux is None:
            print("rss %s : aucune url ne marche" % feed["nom"])
            continue
        for e in flux.entries:
            if not e.get("link"):
                continue
            date = struct_en_iso(e.get("published_parsed") or e.get("updated_parsed"))
            texte = e.get("summary", "")
            if e.get("content"):
                texte = e["content"][0].get("value", texte)
            items.append(nouvel_item(
                source=feed["nom"],
                type="article",
                title=e.get("title", ""),
                url=e["link"],
                published_at=date,
                content=nettoyer_html(texte),
                techno=feed["techno"] or "Autre",
            ))
    return items
