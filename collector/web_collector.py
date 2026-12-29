from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

import config
from collector.utils import nouvel_item


def extraire(html, page):
    soup = BeautifulSoup(html, "html.parser")
    vus = set()
    items = []
    for a in soup.find_all("a", href=True):
        titre = a.get_text(" ", strip=True)
        # on saute les liens de menu (textes trop courts)
        if len(titre) < 30:
            continue
        lien = urljoin(page["url"], a["href"])
        if not lien.startswith("http") or lien in vus:
            continue
        vus.add(lien)

        # on cherche une date et un peu de texte dans le bloc autour du lien
        date = None
        contenu = titre
        parent = a.find_parent(["article", "li", "div"])
        if parent:
            t = parent.find("time")
            if t and t.get("datetime"):
                date = t["datetime"]
            contenu = parent.get_text(" ", strip=True)[:500]

        item = nouvel_item(
            source=page["nom"],
            type="article",
            title=titre,
            url=lien,
            published_at=date,
            content=contenu,
            techno=page["techno"],
        )
        # pas de date sur la page : on le note pour ne pas fausser les tendances
        item["date_inconnue"] = date is None
        items.append(item)
        if len(items) >= config.MAX_PAR_PAGE:
            break
    return items


def collecter():
    items = []
    for page in config.WEB_PAGES:
        try:
            r = requests.get(page["url"], headers=config.HEADERS, timeout=config.TIMEOUT)
            r.raise_for_status()
            items += extraire(r.text, page)
        except Exception as e:
            print("web %s : erreur (%s)" % (page["nom"], e))
    return items
