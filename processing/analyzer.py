import re
from collections import Counter
from datetime import datetime

import pandas as pd

import config

STOPWORDS = set("""
a an the and or of to in on for with is are was were be been this that these those it its as at by from
we our can will has have had not but which their they them than then also into more most such using used use
le la les un une des du de et en dans sur pour avec est sont ete etre ce cet cette ces il elle ils elles nous
vous que qui ne pas plus par au aux ou mais comme sa son ses leur leurs
graph graphs graphe graphes database databases
data your you all when non based create new how what why use using about
fix issue add added support now list here between made first several
""".split())


def extraire_mots(texte):
    mots = re.findall(r"[a-zàâçéèêëîïôûùüÿ][a-zàâçéèêëîïôûùüÿ0-9']{2,}", (texte or "").lower())
    return [m for m in mots if m not in STOPWORDS]


def nettoyer(texte):
    texte = re.sub(r"https?://\S+", " ", texte or "")
    texte = re.sub(r"[#*`>_\[\]()|]", " ", texte)
    return re.sub(r"[ \t]+", " ", texte)


def resumer(texte, nb=2):
    texte = nettoyer(texte)
    phrases = re.split(r"(?<=[.!?])\s+|\n+", texte)
    phrases = [p.strip() for p in phrases if len(p.strip()) >= 30]
    if len(phrases) <= nb:
        return " ".join(phrases)[:400]

    freq = Counter(extraire_mots(texte))
    scores = []
    for i, p in enumerate(phrases):
        mots = extraire_mots(p)
        if not mots:
            continue
        scores.append((sum(freq[m] for m in mots) / len(mots), i))
    # on prend les meilleures phrases puis on les remet dans l'ordre du texte
    meilleures = sorted(sorted(scores, reverse=True)[:nb], key=lambda x: x[1])
    return " ".join(phrases[i] for _, i in meilleures)[:400]


def est_recent(date_iso):
    try:
        d = datetime.fromisoformat(str(date_iso).replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        # date illisible : on ne bloque pas l'alerte
        return True
    return (datetime.now() - d).days <= config.ALERTE_JOURS


def est_alerte(item):
    # date inconnue : on ne sait pas si c'est recent, donc pas d'alerte
    if item.get("date_inconnue"):
        return 0
    if not est_recent(item.get("published_at")):
        return 0
    # on saute les pre-releases
    if item.get("type") == "release":
        return 0 if item.get("prerelease") else 1
    if item.get("type") in ("article", "paper"):
        if re.search(r"\bgql\b", (item.get("title") or "").lower()):
            return 1
    return 0


def tendances(items, top=5):
    lignes = []
    for it in items:
        # on ignore les items sans vraie date
        if it.get("date_inconnue"):
            continue
        mois = (it.get("published_at") or "")[:7]
        for mot in extraire_mots((it.get("title") or "") + " " + (it.get("summary") or "")):
            lignes.append((mois, mot))
    if not lignes:
        return {}
    df = pd.DataFrame(lignes, columns=["mois", "mot"])
    comptes = df.groupby(["mois", "mot"]).size().reset_index(name="n")
    comptes = comptes.sort_values(["mois", "n", "mot"], ascending=[True, False, True])
    res = {}
    for mois, groupe in comptes.groupby("mois"):
        res[mois] = [(r.mot, int(r.n)) for r in groupe.head(top).itertuples()]
    return res


def analyser(items):
    for it in items:
        it["summary"] = resumer(it.get("content") or "") or (it.get("title") or "")
        it["is_alert"] = est_alerte(it)
    return items
