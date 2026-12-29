import re
from datetime import datetime

from bs4 import BeautifulSoup


def maintenant():
    return datetime.now().isoformat(timespec="seconds")


def nettoyer_html(texte):
    if not texte:
        return ""
    texte = BeautifulSoup(texte, "html.parser").get_text(" ")
    return re.sub(r"\s+", " ", texte).strip()


def struct_en_iso(st):
    # st vient de feedparser (time.struct_time)
    if not st:
        return None
    return datetime(*st[:6]).isoformat(timespec="seconds")


def nouvel_item(source, type, title, url, published_at=None, content="", techno="Autre"):
    return {
        "source": source,
        "type": type,
        "techno": techno,
        "title": (title or "").strip(),
        "url": url,
        "published_at": published_at or maintenant(),
        "content": content or "",
        "summary": "",
        "category": "autre",
        "score": 0.0,
        "is_alert": 0,
        "collected_at": maintenant(),
    }
