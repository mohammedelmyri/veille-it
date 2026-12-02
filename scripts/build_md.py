#!/usr/bin/env python3
"""Génère le fichier Markdown du jour à partir de data.json.
Usage : python3 -I build_md.py data.json <dossier du dépôt>
Écrit <dépôt>/AAAA/MM/AAAA-MM-JJ.md et met à jour <dépôt>/README.md.
"""
import json, sys, os
from datetime import datetime, timezone, timedelta

src, repo = sys.argv[1], sys.argv[2]
d = json.load(open(src, encoding="utf-8"))
gen = datetime.fromisoformat(d["generated"].replace("Z", "+00:00"))
try:
    from zoneinfo import ZoneInfo
    local = gen.astimezone(ZoneInfo("Africa/Casablanca"))
except Exception:
    local = gen.astimezone(timezone(timedelta(hours=1)))

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
date_fr = f"{JOURS[local.weekday()]} {local.day} {MOIS[local.month-1]} {local.year}"
CATS = [("cyber", "Cybersécurité"), ("ia", "IA et données"), ("cloud", "Cloud et infrastructure"),
        ("biz", "Business et marché"), ("tech", "Produits et tech")]

def md(s):
    return str(s or "").replace("|", "\\|").replace("[", "\\[").replace("]", "\\]").replace("\n", " ").strip()

def fdate(s):
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
        if t.tzinfo is None:
            return f"{t.day} {MOIS[t.month-1]}"
        t = t.astimezone(local.tzinfo)
        return f"{t.day} {MOIS[t.month-1]}, {t.hour}h{t.minute:02d}"
    except Exception:
        return ""

items = d["items"]
sources = sorted({i["s"] for i in items})
L = [f"# Veille IT du {date_fr}", "",
     f"Mise à jour à {local.hour}h{local.minute:02d} (heure de Casablanca). {len(items)} articles de {len(sources)} sources, {len(d.get('alerts', []))} alertes CERT-FR.", "",
     "Sommaire : " + " · ".join(f"[{l}](#{l.lower().replace(' ', '-').replace('é', 'é')})" for k, l in CATS if any(i.get('c') == k for i in items)), ""]
if d.get("alerts"):
    L += ["## Alertes de sécurité CERT-FR", ""]
    for a in d["alerts"]:
        L += [f"- **[{md(a['t'])}]({a['u']})** ({fdate(a.get('d'))})  ", f"  {md(a.get('r'))}"]
    L.append("")
for k, l in CATS:
    g = [i for i in items if i.get("c") == k]
    if not g:
        continue
    L += [f"## {l}", ""]
    for i in g:
        L += [f"- **[{md(i['t'])}]({i['u']})**  ", f"  _{md(i['s'])}, {fdate(i.get('d'))}_ : {md(i.get('r'))}"]
    L.append("")
L += ["---", f"Sources : {', '.join(sources)}, CERT-FR."]

rel = f"{local.year}/{local.month:02d}/{local:%Y-%m-%d}.md"
path = os.path.join(repo, rel)
os.makedirs(os.path.dirname(path), exist_ok=True)
open(path, "w", encoding="utf-8").write("\n".join(L) + "\n")

# README : édition du jour + index des éditions précédentes
eds = []
for root, _, files in os.walk(repo):
    if "/.git" in root:
        continue
    for f in files:
        if f.endswith(".md") and f[:4].isdigit():
            eds.append(os.path.relpath(os.path.join(root, f), repo))
eds.sort(reverse=True)
R = ["# Veille IT quotidienne", "",
     "Actualités IT, cybersécurité, IA et cloud, regroupées chaque jour à 6h00 (heure de Casablanca).", "",
     f"**Édition du jour : [{date_fr}]({rel})**", "", "## Éditions", ""]
R += [f"- [{os.path.basename(e)[:-3]}]({e})" for e in eds[:60]]
open(os.path.join(repo, "README.md"), "w", encoding="utf-8").write("\n".join(R) + "\n")
print(f"OK : {rel}")
