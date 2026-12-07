#!/usr/bin/env python3
"""Envoie « Le brief du matin » via l'API Brevo.

Lit site/newsletter/latest.json et le fichier HTML qu'il désigne.
Variables d'environnement :
  BREVO_API_KEY (secret GitHub), BREVO_LIST_ID, BREVO_SENDER_EMAIL, BREVO_SENDER_NAME (facultatif)
  MODE = test (envoi de test à BREVO_TEST_EMAIL) ou send (envoi à la liste)
"""
import json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone

API = "https://api.brevo.com/v3"
key = os.environ.get("BREVO_API_KEY", "")
mode = os.environ.get("MODE", "test")
if not key:
    sys.exit("BREVO_API_KEY manquant : ajoutez-le dans Settings > Secrets and variables > Actions.")

def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"api-key": key, "accept": "application/json", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            t = r.read().decode()
            return json.loads(t) if t else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"Brevo {method} {path} : HTTP {e.code} {e.read().decode()[:500]}")

meta = json.load(open("site/newsletter/latest.json", encoding="utf-8"))
today = datetime.now(timezone.utc).date().isoformat()
if mode == "send" and meta["date"] != today:
    print(f"Pas d'édition du jour ({meta['date']} au lieu de {today}) : rien n'est envoyé."); sys.exit(0)
html = open(os.path.join("site", meta["file"]), encoding="utf-8").read()

sender = {"email": os.environ["BREVO_SENDER_EMAIL"], "name": os.environ.get("BREVO_SENDER_NAME") or "Veille IT Maroc"}
name = f"Brief {meta['date']}" + (" (test)" if mode == "test" else "")
body = {"name": name, "subject": meta["subject"], "sender": sender, "htmlContent": html,
        "previewText": meta.get("preheader", "")}
if mode == "send":
    body["recipients"] = {"listIds": [int(os.environ["BREVO_LIST_ID"])]}
camp = call("POST", "/emailCampaigns", body)
cid = camp["id"]
if mode == "test":
    to = [e.strip() for e in os.environ.get("BREVO_TEST_EMAIL", sender["email"]).split(",") if e.strip()]
    call("POST", f"/emailCampaigns/{cid}/sendTest", {"emailTo": to})
    print(f"Envoi de test de la campagne {cid} à {', '.join(to)}")
else:
    call("POST", f"/emailCampaigns/{cid}/sendNow")
    print(f"Campagne {cid} envoyée à la liste {os.environ['BREVO_LIST_ID']}")
