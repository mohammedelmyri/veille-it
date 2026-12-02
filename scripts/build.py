#!/usr/bin/env python3
"""Génère la page « Veille IT » à partir de data.json.
Usage : python3 -I build.py data.json index.html
"""
import json, sys, re, unicodedata
from datetime import datetime, timezone, timedelta

src, out = sys.argv[1], sys.argv[2]
data = json.load(open(src, encoding="utf-8"))

def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")

RULES = [
    ("cloud", ["secnumcloud"]),
    ("cyber", ["faille", "vulnerab", "cve-", "attaque", "attack", "pirate", "hacker", "malware", "ransomware",
               "rancongiciel", "breach", "fuite", "exploit", "flaw", "phishing", "cyber", "securite", "security",
               "botnet", "spyware", "zero-day", "2fa", "authenticator", "password", "mot de passe", "piegee",
               "chiffrement", "cryptograph", "secure boot", "infostealer", "steal"]),
    ("ia", [" ia ", " ia,", "ia :", " ai ", "ai-", " ai.", "intelligence artificielle", "llm", "openai", "anthropic",
            "agent", "modele", "model", "gpt", "claude", "chatbot", "superintelligence", "open-weight", "robotics"]),
    ("cloud", ["cloud", "aws", "azure", "datacenter", "data center", "processeur", "gpu", "epyc", "quantique",
               "kernel", "linux", "reseau", "serveur", "hetzner", "entra id", "puces", "chips", "nvidia"]),
    ("biz", ["leve ", "raises", "valuation", "md$", "milliard", "billion", "acquiert", "reprend", "rachat",
             "gartner", "depenses", "contrat", "procureur", "justice", "conflit"]),
]

def classify(it):
    text = " " + norm(it["t"] + " " + it.get("r", "")) + " "
    for cat, kws in RULES:
        if any(k in text for k in kws):
            return cat
    return "tech"

seen = set()
items = []
for it in data["items"]:
    key = it["u"].split("?")[0]
    if key in seen:
        continue
    seen.add(key)
    it["c"] = it.get("c") or classify(it)
    items.append(it)
items.sort(key=lambda x: x.get("d") or "", reverse=True)

gen = datetime.fromisoformat(data["generated"].replace("Z", "+00:00"))
payload = {"generated": data["generated"], "items": items, "alerts": data.get("alerts", [])}
blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
try:
    from zoneinfo import ZoneInfo
    local = gen.astimezone(ZoneInfo("Africa/Casablanca"))
except Exception:
    local = gen.astimezone(timezone(timedelta(hours=1)))
date_fr = f"{JOURS[local.weekday()]} {local.day} {MOIS[local.month-1]} {local.year}"
heure = f"{local.hour}h{local.minute:02d}"

html = open(__file__.replace("build.py", "template.html"), encoding="utf-8").read()
html = html.replace("__DATE__", date_fr).replace("__HEURE__", heure).replace("__DATA__", blob)
open(out, "w", encoding="utf-8").write(html)
print(f"OK : {len(items)} articles, {len(payload['alerts'])} alertes -> {out}")
