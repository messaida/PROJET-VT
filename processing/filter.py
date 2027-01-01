import json
import os
import re
from datetime import datetime

import config

TRAIN_PATH = os.path.join(config.SAMPLE_DIR, "train.json")
_modele = None


def texte_item(item):
    return ((item.get("title") or "") + " " + (item.get("content") or "")[:2000]).lower()


def contient(mot, texte):
    # mot entier pour les mots courts (rag, gql...), debut de mot pour les autres
    motif = r"\b" + re.escape(mot)
    if len(mot) <= 4:
        motif += r"\b"
    return re.search(motif, texte) is not None


def techno_dans_texte(item):
    titre = (item.get("title") or "").lower()
    texte = texte_item(item)
    for zone in (titre, texte):
        for techno, mots in config.MOTS_TECHNO.items():
            if any(contient(m, zone) for m in mots):
                return techno
    return "Autre"


def detecter_techno(item):
    # si la source donne deja la techno on la garde
    if item.get("techno") and item["techno"] != "Autre":
        return item["techno"]
    return techno_dans_texte(item)


def calculer_score(item, techno):
    titre = (item.get("title") or "").lower()
    texte = texte_item(item)
    # bonus complet si la techno est citee dans le texte, petit bonus si elle vient juste de la source
    if techno_dans_texte(item) != "Autre":
        score = 3.0
    elif techno != "Autre":
        score = 1.0
    else:
        score = 0.0
    for mot in config.MOTS_PERTINENTS:
        if contient(mot, titre):
            score += 2
        elif contient(mot, texte):
            score += 1
    return score


def categorie_mots_cles(item):
    titre = (item.get("title") or "").lower()
    texte = texte_item(item)
    meilleur, meilleur_score = "autre", 0
    for cat, mots in config.MOTS_CATEGORIE.items():
        s = 0
        for mot in mots:
            if contient(mot, titre):
                s += 2
            elif contient(mot, texte):
                s += 1
        if s > meilleur_score:
            meilleur, meilleur_score = cat, s
    return meilleur


def charger_modele():
    global _modele
    if _modele is not None:
        return _modele
    try:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline

        with open(TRAIN_PATH, encoding="utf-8") as f:
            data = json.load(f)
        modele = make_pipeline(
            TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True),
            LogisticRegression(max_iter=1000),
        )
        modele.fit([d["text"] for d in data], [d["category"] for d in data])
        _modele = modele
    except Exception as e:
        print("classifieur indisponible (%s), on garde les mots-cles" % e)
        _modele = False
    return _modele


def categorie_ml(item):
    modele = charger_modele()
    if not modele:
        return None
    proba = modele.predict_proba([texte_item(item)])[0]
    i = proba.argmax()
    if proba[i] < config.SEUIL_ML:
        return None
    return modele.classes_[i]


def choisir_categorie(item):
    # une release va toujours dans mises_a_jour
    if item.get("type") == "release":
        return "mises_a_jour"
    return categorie_ml(item) or categorie_mots_cles(item)


def parle_de_graphes(item):
    texte = texte_item(item)
    motif = r"\bgraphs?\b|\bgraphrag\b|\bgnn\b|\bcypher\b|\bgql\b|\bsparql\b|\bgremlin\b"
    return re.search(motif, texte) is not None


def trop_ancien(item):
    if item.get("date_inconnue"):
        return False
    try:
        d = datetime.fromisoformat(str(item.get("published_at")).replace("Z", "+00:00"))
    except ValueError:
        return False
    return (datetime.now() - d.replace(tzinfo=None)).days > config.AGE_MAX_JOURS


def filtrer(items):
    vus_url = set()
    vus_titre = set()
    gardes = []
    for it in items:
        url = it.get("url")
        titre_norm = re.sub(r"\W+", " ", (it.get("title") or "").lower()).strip()
        # on saute les doublons
        if not url or url in vus_url or (titre_norm and titre_norm in vus_titre):
            continue
        vus_url.add(url)
        vus_titre.add(titre_norm)
        # la veille porte sur le recent
        if trop_ancien(it):
            continue

        techno = detecter_techno(it)
        it["techno"] = techno
        it["score"] = calculer_score(it, techno)
        # les releases des repos suivis sont toujours gardees
        if it.get("type") != "release" and it["score"] < config.SEUIL_SCORE:
            continue
        # sans techno connue, il faut au moins que le texte parle de graphes
        if it.get("type") != "release" and techno == "Autre" and not parle_de_graphes(it):
            continue
        it["category"] = choisir_categorie(it)
        gardes.append(it)
    return gardes
