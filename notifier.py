import os
import smtplib
import sys
from datetime import datetime, timedelta
from email.message import EmailMessage

from dotenv import load_dotenv

import db

load_dotenv()

FORMAT = "%Y-%m-%dT%H:%M:%S"


def il_y_a(heures):
    return (datetime.now() - timedelta(hours=heures)).strftime(FORMAT)


def creer_mail(alertes):
    lignes = [f"{len(alertes)} alerte(s) GraphWatch", ""]
    for a in alertes:
        lignes.append(f"- [{a['techno']}] {a['title']}")
        lignes.append(f"  {a['summary'] or ''}")
        lignes.append(f"  {a['url']}")
        lignes.append("")
    mail = EmailMessage()
    mail["Subject"] = f"GraphWatch : {len(alertes)} alerte(s)"
    mail["From"] = os.getenv("SMTP_USER") or "graphwatch@localhost"
    mail["To"] = os.getenv("ALERT_TO") or "destinataire@example.org"
    mail.set_content("\n".join(lignes))
    return mail


def envoyer_alertes(depuis=None):
    # renvoie "rien", "dry-run" ou "envoyé"
    alertes = db.get_alerts_since(depuis or il_y_a(24))
    if not alertes:
        print("Aucune nouvelle alerte")
        return "rien"

    mail = creer_mail(alertes)
    user = os.getenv("SMTP_USER")
    mdp = os.getenv("SMTP_PASSWORD")
    if not (user and mdp and os.getenv("ALERT_TO")):
        print("--- DRY-RUN (identifiants non configurés) ---")
        print("Objet :", mail["Subject"])
        print("A :", mail["To"])
        print(mail.get_content())
        return "dry-run"

    hote = os.getenv("SMTP_HOST") or "smtp.gmail.com"
    port = int(os.getenv("SMTP_PORT") or 587)
    with smtplib.SMTP(hote, port, timeout=30) as serveur:
        serveur.starttls()
        serveur.login(user, mdp)
        serveur.send_message(mail)
    print("Mail envoyé à", mail["To"])
    return "envoyé"


def tache(heures=6):
    # collecte puis envoi des alertes récentes
    debut = il_y_a(0)
    try:
        import run_pipeline
        print(run_pipeline.run())
        # seulement les nouvelles, pour ne pas renvoyer les mêmes
        envoyer_alertes(depuis=debut)
    except Exception as e:
        print("Erreur dans la tâche planifiée :", e)


def planifier(heures=6):
    if os.getenv("SCHEDULER", "1") == "0":
        return None
    from apscheduler.schedulers.background import BackgroundScheduler
    planif = BackgroundScheduler()
    planif.add_job(tache, "interval", hours=heures)
    planif.start()
    print(f"Planificateur actif (toutes les {heures} h)")
    return planif


if __name__ == "__main__":
    db.init_db()
    if "--collecte" in sys.argv:
        tache()
    else:
        envoyer_alertes()
