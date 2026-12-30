import notifier


def test_dry_run(donnees, capsys):
    assert notifier.envoyer_alertes() == "dry-run"
    assert "DRY-RUN" in capsys.readouterr().out


def test_sans_alerte():
    assert notifier.envoyer_alertes() == "rien"


def test_envoi_smtp(donnees, monkeypatch):
    # faux serveur SMTP pour ne rien envoyer
    envoyes = []

    class FauxSMTP:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def starttls(self):
            pass

        def login(self, user, mdp):
            pass

        def send_message(self, mail):
            envoyes.append(mail)

    monkeypatch.setattr(notifier.smtplib, "SMTP", FauxSMTP)
    monkeypatch.setenv("SMTP_USER", "a@example.org")
    monkeypatch.setenv("SMTP_PASSWORD", "x")
    monkeypatch.setenv("ALERT_TO", "b@example.org")
    assert notifier.envoyer_alertes() == "envoyé"
    assert envoyes[0]["To"] == "b@example.org"
