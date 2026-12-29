import time

import feedparser
import requests

import config
from collector.utils import nettoyer_html, nouvel_item


def collecter():
    items = []
    for i, requete in enumerate(config.ARXIV_QUERIES):
        try:
            # arxiv demande de laisser quelques secondes entre deux appels
            if i > 0:
                time.sleep(3)
            params = {
                "search_query": requete,
                "sortBy": "submittedDate",
                "sortOrder": "descending",
                "max_results": config.ARXIV_MAX,
            }
            r = requests.get(config.ARXIV_URL, params=params, headers=config.HEADERS,
                             timeout=config.TIMEOUT)
            r.raise_for_status()
            flux = feedparser.parse(r.content)
            for e in flux.entries:
                items.append(nouvel_item(
                    source="arXiv",
                    type="paper",
                    title=nettoyer_html(e.get("title", "")),
                    url=e.get("link"),
                    published_at=e.get("published"),
                    content=nettoyer_html(e.get("summary", "")),
                ))
        except Exception as e:
            print("arxiv %s : erreur (%s)" % (requete, e))
    return items
