#!/usr/bin/env python3
"""Génère le site complet « Veille IT Maroc » (v3), en français et en anglais, à partir de data.json.
Usage : python3 -I build_v3.py data.json <dossier de sortie> [<dossier des éditions .md>]
Écrit : index.html (À la une), une page par rubrique du menu (essentiel.html, maroc.html, cyber.html,
ia.html, cloud.html, business.html, tech.html), a/<id>.html (une page par article), archives/, alertes/, a-propos.html,
contact.html, sitemap.xml, robots.txt, feed.xml, assets/ ; et la version anglaise dans en/
(mêmes chemins, textes anglais tirés des champs *_en de data.json, voir i18n.py).
Le français reste la langue par défaut (/), l'anglais est sous /en/ (balises hreflang).
Réglages en tête de fichier : SITE (adresse publique), NEWSLETTER_ACTION, LAUNCH.
"""
import json, sys, os, re, html, shutil, unicodedata, glob
from datetime import datetime, timezone, timedelta, date

SITE = os.environ.get("VIM_SITE", "https://veilleitmaroc.veilleitmaroc.workers.dev")
NEWSLETTER_ACTION = os.environ.get("VIM_NEWSLETTER", "")   # URL du formulaire Brevo / Substack, vide = « bientôt »
LAUNCH = date(2026, 12, 1)                                 # N° 1 = 2 décembre 2026
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from i18n import (S, LBL as LBLS, OG_LOCALE, ITEM_FIELDS, ALERT_FIELDS, loc, date_long, date_short, cap,
                  translate_template, MENU, MENU_LBL, PAGES, CAT_PAGE, page_text, NEXT)
from i18n_ar import (BANNER_AR, EV_TYPE_AR, RTL_CSS, FONTS_AR, n_art, n_src, n_alert, n_ev, n_ed, n_day, n_month, n_news)
TR_LANGS = ("en", "ar")                     # langues traduites (champs *_en, *_ar de data.json)
def NUM(lang, kind, n):
    """Nombre accompagné de son nom ; en arabe, l'accord dépend du nombre (fonctions n_* de i18n_ar)."""
    return {"art": n_art, "src": n_src, "alert": n_alert, "ev": n_ev, "ed": n_ed, "day": n_day, "month": n_month, "news": n_news}[kind](n) if lang == "ar" else n

src, out = sys.argv[1], sys.argv[2]
mddir = sys.argv[3] if len(sys.argv) > 3 else None
data = json.load(open(src, encoding="utf-8"))

def norm(s):
    s = unicodedata.normalize("NFD", (s or "").lower())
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
    text = " " + norm(it["t"] + " " + it.get("to", "") + " " + it.get("r", "")) + " "
    for cat, kws in RULES:
        if any(k in text for k in kws):
            return cat
    return "tech"

def fnv(s):  # même hachage que assets/art.js (VIM.hsh)
    h = 2166136261
    for ch in s:
        h ^= ord(ch) if ord(ch) < 0x10000 else (0xD800 + ((ord(ch) - 0x10000) >> 10))
        h = (h * 16777619) & 0xFFFFFFFF
    return h

def b36(n):
    s = ""
    while True:
        n, r = divmod(n, 36); s = "0123456789abcdefghijklmnopqrstuvwxyz"[r] + s
        if not n: return s

seen, items = set(), []
for it in data["items"]:
    key = it["u"].split("?")[0]
    if key in seen: continue
    seen.add(key)
    it["c"] = it.get("c") or classify(it)
    it["id"] = "a" + b36(fnv(it["u"]))
    items.append(it)
items.sort(key=lambda x: x.get("d") or "", reverse=True)

# ---------- photo de remplacement (article sans image à la source) ----------
# Vraies photos Wikimedia Commons sous licence libre, choisies selon le sujet du titre.
_C = "https://upload.wikimedia.org/wikipedia/commons/thumb/"
def _cm(h, f): return _C + h + "/" + f + "/960px-" + f
PH_LIB = {
    "hackA": (_cm("8/81", "A_Hacker_Works_at_a_COmputer_in_a_Dark_Room.png"), "Microbiz Mag, CC BY 2.0"),
    "hackB": (_cm("f/f8", "A_Hacker_or_Cyber_Criminal_-_hooded_in_a_dark_room_with_computer_screens.png"), "Microbiz Mag, CC BY 2.0"),
    "lock": (_cm("9/95", "Padlock_with_chain.jpg"), "Lacz02, CC BY-SA 4.0"),
    "binary": (_cm("c/cf", "Binary_Code.jpg"), "Cncplayer, CC BY-SA 3.0"),
    "code": (_cm("e/ef", "Programming_code.jpg"), "Martin Vorel, CC BY-SA 4.0"),
    "dc": (_cm("d/d5", "Virginia_Tech_-_data_center.jpg"), "Christopher Bowns, CC BY-SA 2.0"),
    "noc1": (_cm("f/fe", "Control_Room_DSC0028.jpg"), "Arielinson, CC BY-SA 4.0"),
    "noc2": (_cm("a/aa", "Control_Room_DSC0038.jpg"), "Arielinson, CC BY-SA 4.0"),
    "devices": (_cm("d/d8", "Media_multitasking.jpg"), "William Iven, CC0"),
    "robot": (_cm("3/32", "043_MNACTEC_%28Terrassa%29%2C_exposici%C3%B3_temporal_Robots%2C_%C3%A0mbit_dels_robots_humanoides.jpg"), "Enric, CC BY-SA 4.0"),
    "casa": (_cm("a/a0", "CFC_Casa_Tower.jpg"), "Turdyfirst, CC BY-SA 4.0"),
    "hack6": (_cm("e/e9", "Hacker_with_laptop_%2849855494198%29.jpg"), "Yuri Samoilov, CC BY 2.0"),
    "hack10": (_cm("8/85", "Hacker_typing_on_a_Linux_laptop_-_Milano_2022.jpg"), "Kowalski7cc, CC0"),
    "srv": (_cm("e/e0", "A_view_of_the_server_room_at_The_National_Archives.jpg"), "The National Archives (UK), CC BY 3.0"),
    "pdc": (_cm("1/11", "PDC_server_room.jpg"), "Esquilo, CC BY-SA 3.0"),
    "net": (_cm("e/e3", "Network_cables_and_switch.jpg"), "ProjectManhattan, CC BY-SA 3.0"),
    "soc": (_cm("5/5a", "NSOC-2012.jpg"), "NSA, domaine public"),
    "ransom": (_cm("8/82", "Locky_ransomware_source_code.jpg"), "Christiaan Colen, CC BY-SA 2.0"),
    "finger": (_cm("6/67", "Fingerprint_scanner_identification.jpg"), "Rachmaninoff, CC BY-SA 3.0"),
    "login": (_cm("4/47", "Username_and_password_20170626.jpg"), "Santeri Viinamäki, CC BY-SA 4.0"),
}
PH_RULES = [
    (r"data.?center|datacenter|cloud|serveur|server|hyperviseur|hypervisor|IIS|Azure|AWS|stockage", ["dc", "srv", "pdc", "net", "noc2"]),
    (r"hors ligne|offline|panne|outage|production|perturb|disrupt", ["noc1", "noc2", "soc", "net"]),
    (r"fuite|breach|vol de données|data theft|pirat|hack|cyberattaque|cyberattack|ransomware|rançon|infostealer|intrusion|compromet|exfiltr", ["hackA", "hack6", "ransom", "hackB", "hack10", "soc"]),
    (r"faille|vulnérab|vulnerab|CVE|correctif|patch|zero.?day|exploit", ["binary", "lock", "hack10", "code", "ransom"]),
    (r"clé|key|certificat|chiffr|encrypt|crypto|authentif|identifiant|mot de passe|password", ["lock", "login", "finger", "binary"]),
    (r"GitHub|WordPress|code|open source|développeur|developer|SSH|Wireshark|Linux|Windows", ["code", "hack10", "devices"]),
    (r"robot|IA |AI |agent|intelligence artificielle|LLM|modèle", ["robot", "code"]),
    (r"Maroc|Morocco|Casablanca|Rabat", ["casa"]),
]
PH_CAT = {"cyber": ["hackA", "lock", "hack6", "binary", "login", "hackB", "soc", "finger", "hack10", "net", "ransom"], "ia": ["robot", "code"], "cloud": ["dc", "srv", "pdc", "net", "noc2"], "biz": ["devices", "code"], "tech": ["devices", "code"], "maroc": ["casa"]}
PH_TURN = {}
def photo_pick(it):
    t = (it.get("to") or "") + " " + (it.get("t") or "")
    pool = next((k for r, k in PH_RULES if re.search(r, t, re.I)), None) or PH_CAT.get(it.get("c"), ["devices"])
    # tour à tour dans la liste (articles triés par date) : deux cartes voisines n'ont pas la même photo
    k = tuple(pool); n = PH_TURN.get(k, fnv(",".join(pool)) % len(pool)); PH_TURN[k] = n + 1
    src, by = PH_LIB[pool[n % len(pool)]]
    return src, by + " · Wikimedia Commons"
def photo_fallback(it):
    """Sans image : photo libre selon le sujet. Avec une image de la source : photo libre gardée en secours
    (fi, fc), affichée si l'image de la source ne se charge pas."""
    if not it.get("u"): return
    src, by = photo_pick(it)
    if not (it.get("i") or "").startswith(("https://", "img/")): it["i"], it["ic"] = src, by
    elif not it.get("ic"): it["fi"], it["fc"] = src, by
for it in items: photo_fallback(it)

gen = datetime.fromisoformat(data["generated"].replace("Z", "+00:00"))
try:
    from zoneinfo import ZoneInfo
    local = gen.astimezone(ZoneInfo("Africa/Casablanca"))
except Exception:
    local = gen.astimezone(timezone(timedelta(hours=1)))
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
def date_fr(d): return f"{JOURS[d.weekday()]} {d.day} {MOIS[d.month-1]} {d.year}"
heure = f"{local.hour}h{local.minute:02d}"
edn = max(1, (local.date() - LAUNCH).days)
LBL = {"maroc": "Maroc", "cyber": "Cybersécurité", "ia": "IA et données", "cloud": "Cloud et infrastructure",
       "biz": "Business et marché", "tech": "Produits et tech"}
E = lambda s: html.escape(str(s or ""), quote=True)

def tpl(name): return open(os.path.join(HERE, name), encoding="utf-8").read()
logo = tpl("logo.svg")
os.makedirs(os.path.join(out, "a"), exist_ok=True)
os.makedirs(os.path.join(out, "archives"), exist_ok=True)
os.makedirs(os.path.join(out, "assets"), exist_ok=True)
for f, dst in [("art.js", "assets/art.js"), ("favicon.svg", "favicon.svg"),
               ("apple-touch-icon.png", "apple-touch-icon.png"), ("og.png", "og.png")]:
    shutil.copy(os.path.join(HERE, f), os.path.join(out, dst))
# version des feuilles de style et scripts : les navigateurs gardent assets/ 7 jours en cache (_headers),
# le paramètre ?v= change dès que site.css ou art.js change, pour que chacun voie tout de suite la nouvelle version
# motifs des bandeaux (zellige et arc), écrits depuis le code : le dossier partagé ajoute des métadonnées aux fichiers .svg
ZELLIGE_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120"><rect width="120" height="120" fill="#14232b"/><rect x="-5" y="-5" width="10" height="10" transform="rotate(45 0 0)" fill="#b5321f"/><rect x="-5" y="55" width="10" height="10" transform="rotate(45 0 60)" fill="#b5321f"/><rect x="-5" y="115" width="10" height="10" transform="rotate(45 0 120)" fill="#b5321f"/><rect x="55" y="-5" width="10" height="10" transform="rotate(45 60 0)" fill="#b5321f"/><rect x="55" y="55" width="10" height="10" transform="rotate(45 60 60)" fill="#b5321f"/><rect x="55" y="115" width="10" height="10" transform="rotate(45 60 120)" fill="#b5321f"/><rect x="115" y="-5" width="10" height="10" transform="rotate(45 120 0)" fill="#b5321f"/><rect x="115" y="55" width="10" height="10" transform="rotate(45 120 60)" fill="#b5321f"/><rect x="115" y="115" width="10" height="10" transform="rotate(45 120 120)" fill="#b5321f"/><polygon points="58.80,30.00 50.10,38.33 50.36,50.36 38.33,50.10 30.00,58.80 21.67,50.10 9.64,50.36 9.90,38.33 1.20,30.00 9.90,21.67 9.64,9.64 21.67,9.90 30.00,1.20 38.33,9.90 50.36,9.64 50.10,21.67" fill="#0f5b44" stroke="#0b1216" stroke-width="2.4" stroke-linejoin="round"/><polygon points="44.41,35.97 38.44,38.44 35.97,44.41 30.00,41.94 24.03,44.41 21.56,38.44 15.59,35.97 18.06,30.00 15.59,24.03 21.56,21.56 24.03,15.59 30.00,18.06 35.97,15.59 38.44,21.56 44.41,24.03 41.94,30.00" fill="#e8a317" stroke="#0b1216" stroke-width="1.6" stroke-linejoin="round"/><circle cx="30.0" cy="30.0" r="3.90" fill="#0b1216"/><polygon points="118.80,30.00 110.10,38.33 110.36,50.36 98.33,50.10 90.00,58.80 81.67,50.10 69.64,50.36 69.90,38.33 61.20,30.00 69.90,21.67 69.64,9.64 81.67,9.90 90.00,1.20 98.33,9.90 110.36,9.64 110.10,21.67" fill="#1f5f82" stroke="#0b1216" stroke-width="2.4" stroke-linejoin="round"/><polygon points="104.41,35.97 98.44,38.44 95.97,44.41 90.00,41.94 84.03,44.41 81.56,38.44 75.59,35.97 78.06,30.00 75.59,24.03 81.56,21.56 84.03,15.59 90.00,18.06 95.97,15.59 98.44,21.56 104.41,24.03 101.94,30.00" fill="#f3ead8" stroke="#0b1216" stroke-width="1.6" stroke-linejoin="round"/><circle cx="90.0" cy="30.0" r="3.90" fill="#0b1216"/><polygon points="58.80,90.00 50.10,98.33 50.36,110.36 38.33,110.10 30.00,118.80 21.67,110.10 9.64,110.36 9.90,98.33 1.20,90.00 9.90,81.67 9.64,69.64 21.67,69.90 30.00,61.20 38.33,69.90 50.36,69.64 50.10,81.67" fill="#1f5f82" stroke="#0b1216" stroke-width="2.4" stroke-linejoin="round"/><polygon points="44.41,95.97 38.44,98.44 35.97,104.41 30.00,101.94 24.03,104.41 21.56,98.44 15.59,95.97 18.06,90.00 15.59,84.03 21.56,81.56 24.03,75.59 30.00,78.06 35.97,75.59 38.44,81.56 44.41,84.03 41.94,90.00" fill="#f3ead8" stroke="#0b1216" stroke-width="1.6" stroke-linejoin="round"/><circle cx="30.0" cy="90.0" r="3.90" fill="#0b1216"/><polygon points="118.80,90.00 110.10,98.33 110.36,110.36 98.33,110.10 90.00,118.80 81.67,110.10 69.64,110.36 69.90,98.33 61.20,90.00 69.90,81.67 69.64,69.64 81.67,69.90 90.00,61.20 98.33,69.90 110.36,69.64 110.10,81.67" fill="#0f5b44" stroke="#0b1216" stroke-width="2.4" stroke-linejoin="round"/><polygon points="104.41,95.97 98.44,98.44 95.97,104.41 90.00,101.94 84.03,104.41 81.56,98.44 75.59,95.97 78.06,90.00 75.59,84.03 81.56,81.56 84.03,75.59 90.00,78.06 95.97,75.59 98.44,81.56 104.41,84.03 101.94,90.00" fill="#e8a317" stroke="#0b1216" stroke-width="1.6" stroke-linejoin="round"/><circle cx="90.0" cy="90.0" r="3.90" fill="#0b1216"/><polygon points="63.20,30.00 54.17,40.01 53.48,53.48 40.01,54.17 30.00,63.20 19.99,54.17 6.52,53.48 5.83,40.01 -3.20,30.00 5.83,19.99 6.52,6.52 19.99,5.83 30.00,-3.20 40.01,5.83 53.48,6.52 54.17,19.99" fill="none" stroke="#e9dcc0" stroke-opacity=".55" stroke-width="1.2"/><polygon points="123.20,30.00 114.17,40.01 113.48,53.48 100.01,54.17 90.00,63.20 79.99,54.17 66.52,53.48 65.83,40.01 56.80,30.00 65.83,19.99 66.52,6.52 79.99,5.83 90.00,-3.20 100.01,5.83 113.48,6.52 114.17,19.99" fill="none" stroke="#e9dcc0" stroke-opacity=".55" stroke-width="1.2"/><polygon points="63.20,90.00 54.17,100.01 53.48,113.48 40.01,114.17 30.00,123.20 19.99,114.17 6.52,113.48 5.83,100.01 -3.20,90.00 5.83,79.99 6.52,66.52 19.99,65.83 30.00,56.80 40.01,65.83 53.48,66.52 54.17,79.99" fill="none" stroke="#e9dcc0" stroke-opacity=".55" stroke-width="1.2"/><polygon points="123.20,90.00 114.17,100.01 113.48,113.48 100.01,114.17 90.00,123.20 79.99,114.17 66.52,113.48 65.83,100.01 56.80,90.00 65.83,79.99 66.52,66.52 79.99,65.83 90.00,56.80 100.01,65.83 113.48,66.52 114.17,79.99" fill="none" stroke="#e9dcc0" stroke-opacity=".55" stroke-width="1.2"/></svg>'
ARCH_SVG = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2400 0 3000 400" width="3000" height="400" preserveAspectRatio="xMaxYMax slice">\n<path fill-rule="evenodd" fill="#10191e" fill-opacity=".88" d="M-2400 0H600V400H-2400Z M 318 400 L 318 212 A 118 118 0 1 1 522 212 L 522 400 Z"/>\n<rect x="282" y="26" width="276" height="400" fill="none" stroke="#e8a317" stroke-width="2" stroke-opacity=".75"/>\n<rect x="290" y="34" width="260" height="400" fill="none" stroke="#e9dcc0" stroke-width="1" stroke-opacity=".4"/>\n<path d="M 318 400 L 318 212 A 118 118 0 1 1 522 212 L 522 400" fill="none" stroke="#e9dcc0" stroke-width="3" stroke-opacity=".85"/>\n<path d="M 308 400 L 308 212 A 128 128 0 1 1 532 212 L 532 400" fill="none" stroke="#d0110a" stroke-width="2" stroke-opacity=".9"/>\n<path d="M 300 400 L 300 212 A 136 136 0 1 1 540 212 L 540 400" fill="none" stroke="#e9dcc0" stroke-width="1" stroke-opacity=".45"/>\n<g fill="#e8a317" fill-opacity=".85"><rect x="296" y="40" width="12" height="12" transform="rotate(45 302 46)"/><rect x="532" y="40" width="12" height="12" transform="rotate(45 538 46)"/></g>\n</svg>'

# bandeaux « Médina » : une vraie photo marocaine par rubrique (Wikimedia Commons, licence libre), frise de zellige en bas
BANNER_PH = {"essentiel": ["https://upload.wikimedia.org/wikipedia/commons/thumb/e/ec/Walls_of_Kasbah_of_Udayas_and_new_Mohammed_VI_Tower_%282024%29.jpg/1280px-Walls_of_Kasbah_of_Udayas_and_new_Mohammed_VI_Tower_%282024%29.jpg", "50% 55%", "Kasbah des Oudayas et tour Mohammed VI, Rabat", "Petar Milošević, CC BY-SA 4.0"], "maroc": ["https://upload.wikimedia.org/wikipedia/commons/thumb/5/51/Tbourida_or_Fantasia_from_Moroccan.jpg/1280px-Tbourida_or_Fantasia_from_Moroccan.jpg", "50% 45%", "Tbourida (fantasia)", "Houssain tork, CC BY-SA 4.0"], "cyber": ["https://upload.wikimedia.org/wikipedia/commons/thumb/8/81/A_Hacker_Works_at_a_COmputer_in_a_Dark_Room.png/1280px-A_Hacker_Works_at_a_COmputer_in_a_Dark_Room.png", "50% 58%", "Illustration : hacker devant un ordinateur", "Microbiz Mag, CC BY 2.0"], "ia": ["https://upload.wikimedia.org/wikipedia/commons/thumb/3/32/043_MNACTEC_%28Terrassa%29%2C_exposici%C3%B3_temporal_Robots%2C_%C3%A0mbit_dels_robots_humanoides.jpg/1280px-043_MNACTEC_%28Terrassa%29%2C_exposici%C3%B3_temporal_Robots%2C_%C3%A0mbit_dels_robots_humanoides.jpg", "50% 40%", "Robot humanoïde", "Enric, CC BY-SA 4.0"], "cloud": ["https://upload.wikimedia.org/wikipedia/commons/thumb/d/d5/Virginia_Tech_-_data_center.jpg/1280px-Virginia_Tech_-_data_center.jpg", "50% 50%", "Allée de serveurs d'un data center", "Christopher Bowns, CC BY-SA 2.0"], "business": ["https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Tickers_%288085342806%29.jpg/1280px-Tickers_%288085342806%29.jpg", "50% 40%", "Bandeau des cours de la Bourse", "Francisco Gonzalez, CC BY 2.0"], "tech": ["https://upload.wikimedia.org/wikipedia/commons/thumb/d/d8/Media_multitasking.jpg/1280px-Media_multitasking.jpg", "50% 78%", "Ordinateur portable et smartphone", "William Iven, CC0"], "agenda": ["https://upload.wikimedia.org/wikipedia/commons/thumb/d/d2/Jemaa_el-Fnaa_at_night.jpg/1280px-Jemaa_el-Fnaa_at_night.jpg", "50% 55%", "Jemaa el-Fna, Marrakech", "procsilas, CC BY 2.0"], "alertes": ["https://upload.wikimedia.org/wikipedia/commons/thumb/f/fe/Control_Room_DSC0028.jpg/1280px-Control_Room_DSC0028.jpg", "50% 45%", "Salle de supervision", "Arielinson, CC BY-SA 4.0"]}
BANNER_EN = {"Koutoubia, Marrakech": "Koutoubia, Marrakesh", "Mosquée Hassan II, Casablanca": "Hassan II Mosque, Casablanca", "Robot humanoïde": "Humanoid robot", "Allée de serveurs d'un data center": "Data center server aisle", "Bab Mansour, Meknès": "Bab Mansour, Meknes", "Bab Bou Jeloud, Fès": "Bab Bou Jeloud, Fez", "Jemaa el-Fna, Marrakech": "Jemaa el-Fna, Marrakesh", "Al Boraq, Tanger": "Al Boraq, Tangier", "Kasbah des Oudayas et tour Mohammed VI, Rabat": "Kasbah of the Udayas and Mohammed VI Tower, Rabat", "Tbourida (fantasia)": "Tbourida (fantasia)", "Illustration : hacker devant un ordinateur": "Illustration: hacker at a computer", "Ordinateur portable et smartphone": "Laptop and smartphone", "Salle de supervision": "Network operations center", "Bandeau des cours de la Bourse": "Stock market ticker"}
def _frieze():
    import math
    def st(cx, cy, R, rot=0):
        r = R * math.cos(math.pi / 4) / math.cos(math.pi / 8); pts = []
        for k in range(16):
            a = math.radians(rot + k * 22.5); rr = R if k % 2 == 0 else r
            pts.append(f"{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}")
        return " ".join(pts)
    s_ = 20; g = f'<rect width="{4*s_}" height="{s_}" fill="#10191e"/>'
    for i, c in enumerate(["#0f5b44", "#e8a317", "#1f5f82", "#d0110a"]):
        g += f'<polygon points="{st(i*s_+s_/2, s_/2, s_/2-1)}" fill="{c}"/><polygon points="{st(i*s_+s_/2, s_/2, s_*.2, 22.5)}" fill="#f3ead8"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{4*s_}" height="{s_}" viewBox="0 0 {4*s_} {s_}">{g}</svg>'
FRIEZE_SVG = _frieze()
def banner_css(sel_of, fr, lang):
    """CSS des bandeaux photo. sel_of(page) donne le sélecteur CSS de la page ; fr = chemin de frieze.svg."""
    base = ("position:relative;background-color:#10191e;background-image:linear-gradient(90deg,rgba(16,25,30,.94) 0,rgba(16,25,30,.72) 48%,rgba(16,25,30,.28) 100%),"
            "linear-gradient(0deg,rgba(16,25,30,.6),rgba(16,25,30,0) 55%),var(--ph);background-size:auto,auto,cover;background-position:0 0,0 0,var(--pp,50% 50%);"
            "background-repeat:no-repeat;border-bottom:0;padding-bottom:calc(clamp(26px,3.6vw,44px) + 12px)!important")
    out = []
    sels = [sel_of(k) for k in BANNER_PH]
    out.append(",".join(sels) + "{" + base + "}")
    out.append(",".join(x + "::before" for x in sels) + "{position:absolute;right:14px;bottom:10px;font:11px/1.3 Inter,sans-serif;color:#dfe5e8;opacity:.8;text-shadow:0 1px 4px rgba(0,0,0,.8);max-width:46%;text-align:right;pointer-events:none}")
    for k, (src, pos, cap, by) in BANNER_PH.items():
        c = BANNER_EN.get(cap, cap) if lang == "en" else (BANNER_AR.get(cap, cap) if lang == "ar" else cap)
        out.append(f'{sel_of(k)}{{--ph:url("{src}");--pp:{pos}}}{sel_of(k)}::before{{content:"Photo : {c} · {by}, Wikimedia Commons"}}'.replace("Photo : ", {"en": "Photo: ", "ar": "صورة: "}.get(lang, "Photo : ")))
    if lang == "ar":   # lecture de droite à gauche : le texte est à droite, le dégradé sombre aussi ; légende à gauche
        out[0] = out[0].replace("linear-gradient(90deg", "linear-gradient(270deg")
        out[1] = out[1].replace("right:14px", "left:14px").replace("text-align:right", "text-align:left")
    out.append("@media(max-width:820px){" + ",".join(sels) + "{background-image:linear-gradient(rgba(16,25,30,.82),rgba(16,25,30,.72)),linear-gradient(0deg,rgba(16,25,30,0),rgba(16,25,30,0)),var(--ph)}" + ",".join(x + "::before" for x in sels) + "{display:none}}")
    return "\n".join(out)

for _n, _t in (("zellige.svg", ZELLIGE_SVG), ("arch.svg", ARCH_SVG), ("frieze.svg", FRIEZE_SVG)):
    open(os.path.join(out, "assets", _n), "w", encoding="utf-8").write(_t)
open(os.path.join(out, "assets", "site.css"), "w", encoding="utf-8").write(
    open(os.path.join(HERE, "site.css"), encoding="utf-8").read() + "\n/* bandeaux photo (générés) */\n"
    + "\n".join(banner_css(lambda k, l=l: f"html[lang={l}] .ph-{k}", "frieze.svg", l) for l in ("fr", "en", "ar")) + "\n"
    + RTL_CSS.replace("<style>", "").replace("</style>", "") + "\n")
AV = b36(fnv("".join(open(os.path.join(HERE, f), encoding="utf-8").read() for f in ("site.css", "art.js")) + ZELLIGE_SVG + ARCH_SVG + FRIEZE_SVG + json.dumps(BANNER_PH)))
IMG = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "img")
if os.path.isdir(IMG):
    shutil.copytree(IMG, os.path.join(out, "img"), dirs_exist_ok=True)

LANG_OUT = {"fr": out, "en": os.path.join(out, "en"), "ar": os.path.join(out, "ar")}
ROOT = {"fr": "", "en": "../", "ar": "../"}            # racine d'une langue -> racine du site
def lurl(lang, path=""): return f"{SITE}/{path}" if lang == "fr" else f"{SITE}/{lang}/{path}"

def strip_en(o): return {k: v for k, v in o.items() if not k.endswith(("_en", "_ar"))}

def loc_item(it, lang):
    """Article dans la langue voulue. En anglais : t_en, r_en, w_en, q_en, a_en ; à défaut le titre
    original (to) s'il existe, sinon le texte français. « to » devient le titre d'origine s'il diffère."""
    o = loc(it, ITEM_FIELDS, lang)
    if lang != "fr":
        if lang == "en" and not it.get("t_en") and it.get("to"): o["t"] = it["to"]
        orig = it.get("to") or it["t"]
        o["to"] = orig if norm(orig) != norm(o["t"]) else ""
        if not o["to"]: o.pop("to")
    return strip_en(o)

def loc_alert(a, lang):
    o = strip_en(loc(a, ALERT_FIELDS, lang))
    if lang == "en" and o.get("cvss"): o["cvss"] = str(o["cvss"]).replace(",", ".")
    return o

def img_src(i, root):
    v = i.get("i") or ""
    return root + v if v.startswith("img/") else (v if v.startswith("https://") else "")

FLAG_FR = '<svg viewBox="0 0 3 2" aria-hidden="true"><path fill="#0055a4" d="M0 0h1v2H0z"/><path fill="#fff" d="M1 0h1v2H1z"/><path fill="#ef4135" d="M2 0h1v2H2z"/></svg>'
FLAG_EN = ('<svg viewBox="0 0 60 30" aria-hidden="true"><path fill="#012169" d="M0 0h60v30H0z"/><path d="M0 0l60 30M60 0L0 30" stroke="#fff" stroke-width="6"/>'
           '<path d="M0 0l60 30M60 0L0 30" stroke="#c8102e" stroke-width="3"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/>'
           '<path d="M30 0v30M0 15h60" stroke="#c8102e" stroke-width="6"/></svg>')
FLAG_MA = ('<svg viewBox="0 0 30 20" aria-hidden="true"><path fill="#c1272d" d="M0 0h30v20H0z"/>'
           '<path fill="none" stroke="#006233" stroke-width=".9" d="M15 5.2l2.8 8.6-7.3-5.3h9l-7.3 5.3z"/></svg>')
LANG_INFO = [("fr", "FR", FLAG_FR, "Version française", "Français"), ("en", "EN", FLAG_EN, "English version", "English"),
             ("ar", "ع", FLAG_MA, "النسخة العربية", "العربية")]
def lang_switch(lang, r, path=""):
    """Sélecteur de langue FR / EN / ع avec drapeaux (SVG : les drapeaux emoji ne s'affichent pas sous Windows).
    r = préfixe vers la racine du site ; path = page dans la langue (vide : accueil de la langue)."""
    out_ = []
    for l, code, flag, t_other, t_self in LANG_INFO:
        if l == lang:
            out_.append(f'<b aria-current="true" title="{t_self}">{flag}{code}</b>')
        else:
            href = (r + ("" if l == "fr" else l + "/") + path) or "./"
            out_.append(f'<a href="{E(href)}" hreflang="{l}" lang="{l}" title="{t_other}">{flag}{code}</a>')
    return f'<div class="lang" role="group" aria-label="{S[lang]["lang_aria"]}">' + "".join(out_) + '</div>'


def hreflang(path):
    return (f'<link rel="alternate" hreflang="fr" href="{E(lurl("fr", path))}">'
            f'<link rel="alternate" hreflang="en" href="{E(lurl("en", path))}">'
            f'<link rel="alternate" hreflang="ar" href="{E(lurl("ar", path))}">'
            f'<link rel="alternate" hreflang="x-default" href="{E(lurl("fr", path))}">')

def menu(lang, p="", cur=None):
    """Menu principal (le même sur toutes les pages) ; p = préfixe vers la racine de la langue, cur = page courante."""
    return '<div class="links">' + "".join(
        f'<a href="{p}{href}"{" aria-current=\"page\"" if k == cur else ""}>{E(MENU_LBL[lang][k])}</a>'
        for k, href in MENU) + '</div>'

def cur_of(path):
    if path.startswith("alertes"): return "alertes"
    if path.startswith("archives"): return "archives"
    if path == "a-propos.html": return "about"
    if path == "agenda.html": return "agenda"
    return None

# ---------- shared shell for static pages ----------
def make_shell(lang):
    L = S[lang]
    def shell(title, desc, path, body, depth, og_type="website", extra_head="", alt=True, cur=None):
        """path et depth sont relatifs à la racine de la langue (/ ou /en/). alt=False : pas de version dans l'autre langue."""
        p = "../" * depth
        r = p + ROOT[lang]
        url = lurl(lang, path)
        sw = path if alt else ""
        return f"""<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang == "ar" else ""}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
{hreflang(path) if alt else ""}
<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="Veille IT Maroc">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}"><meta property="og:image" content="{SITE}/og.png"><meta property="og:locale" content="{OG_LOCALE[lang]}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="{r}favicon.svg"><link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<meta name="theme-color" content="#d0110a">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=IBM+Plex+Mono:wght@500&family=Source+Serif+4:opsz,wght@8..60,600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/site.css?v={AV}">
{FONTS_AR if lang == "ar" else ""}
{extra_head}
</head>
<body>
<nav class="nav" aria-label="Sections"><div class="wrap">
  <a href="{p}./" aria-label="{L['home_aria']}">{logo}</a>
  {menu(lang, p, cur or cur_of(path))}
  {lang_switch(lang, r, sw)}
</div></nav>
<main class="band"><div class="page">
{body}
</div></main>
{next_block(lang, p, {"alertes/": "alertes", "agenda.html": "agenda", "archives/": "archives", "a-propos.html": "about"}.get(path))}
<footer class="band"><div class="wrap">
  <div><h3>Veille IT Maroc</h3><p>{L['foot_tag']}</p>
  <div class="flinks"><a href="{p}./">{L['foot_today']}</a><a href="{p}alertes/">{L['foot_alerts']}</a><a href="{p}archives/">{L['foot_archives']}</a><a href="{p}a-propos.html">{L['foot_about']}</a><a href="{p}contact.html">{L['foot_contact']}</a><a href="https://www.linkedin.com/company/veille-it-maroc" target="_blank" rel="noopener">LinkedIn</a></div></div>
</div></footer>
<script src="{r}assets/art.js?v={AV}"></script>
</body>
</html>
"""
    return shell

PHOTOS = os.environ.get('VIM_PHOTOS', '1') == '1'

FB_KW = [(w, re.compile(r"(^|[^A-Za-zÀ-ÿ])(" + r + ")", re.I)) for w, r in [("Microsoft", "Microsoft|Windows|Exchange|Outlook|Azure|IIS|Copilot|Teams"), ("Google", "Google|Gemini|Chrome|Android"), ("Apple", "Apple|iPhone|iOS|macOS"), ("OpenAI", "OpenAI|ChatGPT|Altman"), ("Anthropic", "Anthropic|Claude"), ("Meta", "Meta|Facebook|WhatsApp|Instagram"), ("Nvidia", "Nvidia"), ("AWS", "AWS|Amazon"), ("Ivanti", "Ivanti"), ("Fortinet", "Fortinet|FortiOS|FortiGate"), ("Cisco", "Cisco"), ("WordPress", "WordPress"), ("GitHub", "GitHub"), ("Linux", "Linux"), ("Oracle", "Oracle"), ("SAP", "SAP"), ("VMware", "VMware|Broadcom"), ("Samsung", "Samsung"), ("DeepSeek", "DeepSeek"), ("Mistral", "Mistral"), ("Huawei", "Huawei"), ("Intel", "Intel"), ("AMD", "AMD"), ("Okta", "Okta"), ("Cloudflare", "Cloudflare"), ("CISA", "CISA"), ("Ransomware", "ransomware|rançongiciel"), ("Phishing", "phishing|hameçonnage"), ("Zero-day", "zero-day|0-day"), ("Malware", "malware|logiciel malveillant|infostealer|stealer"), ("Fuite de données", "fuite|data breach|leak"), ("Faille", "faille|vulnérabilité|CVE-|vulnerability|flaw"), ("Cyberattaque", "cyberattaque|cyberattack|piratage|hack"), ("Levée de fonds", "lève|levée|raises|funding|financement|tour de table|série [A-D]"), ("Acquisition", "rachète|rachat|acquiert|acquisition|acquires|fusion|merger"), ("Licorne", "licorne|unicorn"), ("Bourse", "IPO|Bourse|introduction en bourse|valorisation"), ("Robotique", "robot"), ("Puces", "puce|semi-conducteur|chip|TSMC|GPU"), ("Data center", "data center|datacenter|centre de données"), ("Télécoms", "5G|télécom|opérateur|fibre|telecom"), ("Satellite", "satellite|spatial|Starlink"), ("Smartphone", "smartphone|téléphone"), ("Régulation", "régulation|réglementation|loi |Commission européenne|DMA|RGPD|CNIL|regulat"), ("Emploi", "emploi|licenci|recrut|jobs|layoff"), ("Startup", "start-up|startup")]]
FB_ICO = {"cyber": '<path d="M12 2 4 5v6c0 5 3.4 9.4 8 11 4.6-1.6 8-6 8-11V5z"/><path d="M9 12l2 2 4-4"/>', "ia": '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/><path d="M10 10h4v4h-4z"/>', "cloud": '<path d="M7 18h10a4 4 0 0 0 .5-8A6 6 0 0 0 6 9a4.5 4.5 0 0 0 1 9z"/>', "biz": '<path d="M3 20h18M6 16V10M11 16V6M16 16v-4M20 8l-5-3-4 3-5-2"/>', "tech": '<rect x="7" y="2" width="10" height="20" rx="2"/><path d="M11 18h2"/>', "maroc": '<path d="M12 3l2.6 6.2L21 9.6l-5 4.3 1.6 6.6L12 17l-5.6 3.5L8 13.9 3 9.6l6.4-.4z"/>'}
FB_SW = set(['Le', 'La', 'Les', 'L', 'Un', 'Une', 'Des', 'De', 'Du', 'Après', 'Avant', 'Comprendre', 'Avec', 'Pour', 'Dans', 'Selon', 'Quand', 'Comment', 'Pourquoi', 'Face', 'Vers', 'Ce', 'Cette', 'Ces', 'Il', 'Elle', 'Plus', 'PDG', 'Numérique', 'Nouveau', 'Nouvelle', 'The', 'A', 'An', 'How', 'Why', 'What', 'After', 'With', 'For', 'New', 'Avec', 'Sur', 'Entre', 'Chez', 'Par', 'Ils', 'Elles', 'On', 'Nos', 'Notre', 'Votre', 'Quel', 'Quelle'])
_PN = re.compile(r"^[A-ZÀ-Ý][\w'’.-]{2,}$"); _PN2 = re.compile(r"^[A-ZÀ-Ý][\w'’.-]{1,}$")
def _pn(t):
    raw = t.split()
    cl = lambda x: re.sub(r"^[LDd]['’]", "", re.sub(r'[»"”),;:!?.]+$', "", re.sub(r'^[«"“(]+', "", x)))
    for k, r0 in enumerate(raw):
        x = cl(r0)
        if _PN.match(x) and x not in FB_SW:
            y = cl(raw[k + 1]) if k + 1 < len(raw) else ""
            return f"{x} {y}" if not re.search(r"[,;:!?.»)]$", r0) and _PN2.match(y) and y not in FB_SW and len(x + y) < 21 else x
    return ""
def fb_static(it, lang):
    t = it.get("t") or ""
    nb = next(k for k, (w, _) in enumerate(FB_KW) if w == "Ransomware")
    w = next((w for w, r in FB_KW[:nb] if r.search(t)), None)
    if not w:
        p = _pn(t)
        if p and t.startswith(p.split(" ")[0]): w = p
    w = w or next((w for w, r in FB_KW[nb:] if r.search(t)), None) or _pn(t) or LBLS[lang].get(it.get("c"), "")
    return (f'<span class="fbk" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{FB_ICO.get(it.get("c"), FB_ICO["tech"])}</svg>'
            f'<b>{E(w)}</b><i>{E(it.get("s") or "")}</i></span>')
_FB_ON = 'onload="var f=this.previousSibling;f&amp;&amp;f.classList&amp;&amp;f.classList.contains(\'fbk\')&amp;&amp;f.remove()"'
def _FB_ERR(ph):
    return ("if(this.dataset.f){var c=this.nextSibling;if(c&amp;&amp;c.className==&#39;credit&#39;)c.textContent=&#39;" + ph.replace("'", "") + "&#39;+this.dataset.c;"
            "this.src=this.dataset.f;this.dataset.f=&#39;&#39;}else{if(this.nextSibling&amp;&amp;this.nextSibling.className==&#39;credit&#39;)this.nextSibling.remove();this.remove()}")
def vis_static(it, label, root, lang):
    if not PHOTOS: return ''
    src = img_src(it, root)
    img = (f'<img src="{E(src)}" alt="" loading="lazy" referrerpolicy="no-referrer" data-f="{E(it.get("fi") or "")}" data-c="{E(it.get("fc") or "")}" {_FB_ON} onerror="{_FB_ERR(S[lang]["photo"])}"><span class="credit">{S[lang]["photo"]}{E(it.get("ic") or it["s"])}</span>') if src else ""
    return f'<span class="vis c-{E(it.get("c") or "")}">{fb_static(it, lang)}{img}<span class="tagc">{E(label)}</span></span>'

def related(it):
    words = {w for w in re.split(r"[^a-z0-9]+", norm(it["t"] + " " + it.get("to", ""))) if len(w) > 4}
    sc = []
    for x in items:
        if x["id"] == it["id"]: continue
        ws = re.split(r"[^a-z0-9]+", norm(x["t"] + " " + x.get("to", "") + " " + x.get("r", "")))
        sc.append((sum(1 for w in ws if w in words) * 3 + (x["c"] == it["c"]), x))
    sc.sort(key=lambda t: -t[0])
    return [x["id"] for _, x in sc[:4]]
REL = {it["id"]: related(it) for it in items}

def fdate(s, lang):
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(local.tzinfo)
        return S[lang]["time_fmt"].format(d=date_short(t.date(), lang), h=t.hour, m=t.minute)
    except Exception:
        return ""

def why_html(i, L):
    if not i.get("w"): return ""
    return (f'<dl class="why"><dt>{E(L["why"])}</dt><dd>{E(i["w"])}</dd>' + (f'<dt>{E(L["who"])}</dt><dd>{E(i["q"])}</dd>' if i.get("q") else "")
            + (f'<dt>{E(L["action"])}</dt><dd>{E(i["a"])}</dd>' if i.get("a") else "") + '</dl>')

# ---------- archives (from the daily Markdown editions) ----------
def md_inline(s):
    s = E(s)
    s = re.sub(r"\*\*\[(.+?)\]\((https?://[^)\s]+)\)\*\*", r'<a href="\2" target="_blank" rel="noopener"><b>\1</b></a>', s)
    s = re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    s = re.sub(r"\[(.+?)\]\(#[^)]*\)", r"\1", s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"_(.+?)_", r"<i>\1</i>", s)
    return s.replace("\\[", "[").replace("\\]", "]").replace("\\|", "|")

CAT_BY_LABEL = {v: k for k, v in LBL.items()}
def parse_md(txt):
    """Relit une édition Markdown (avant les instantanés JSON) : articles par rubrique + alertes."""
    its, als, cur, last = [], [], None, None
    for line in txt.splitlines():
        if line.startswith("## "):
            h = line[3:].strip(); cur = "alerts" if h.startswith("Alertes") else CAT_BY_LABEL.get(h, "tech"); last = None; continue
        m = re.match(r"- \*\*\[(.+?)\]\((\S+?)\)\*\*(?:\s*\((.+?)\))?", line)
        if m and cur:
            t = m.group(1).replace("\\[", "[").replace("\\]", "]")
            if cur == "alerts": last = {"t": t, "u": m.group(2), "r": "", "d": m.group(3) or ""}; als.append(last)
            else: last = {"t": t, "u": m.group(2), "c": cur, "s": "", "r": ""}; its.append(last)
            continue
        if last is not None and line.startswith("  ") and line.strip():
            body = line.strip()
            m2 = re.match(r"_(.+?), (.+?)_ : (.*)", body)
            if m2: last["s"], last["r"] = m2.group(1), m2.group(3)
            else: last["r"] = (last["r"] + " " + body).strip()
    return its, als

def ed_select(its):
    used = set()
    def ok(i): return i["u"] not in used
    def take(i):
        if i: used.add(i["u"])
        return i
    def pick(c): return next((i for i in its if i["c"] == c and ok(i)), None)
    def pickI(c): return next((i for i in its if i["c"] == c and ok(i) and i.get("i")), None)
    lead = take(pick("maroc") or pickI("cyber") or pick("cyber") or (its[0] if its else None))
    pickW = lambda c: next((i for i in its if i["c"] == c and ok(i) and i.get("w")), None) or pick(c)
    ess = [x for x in (take(pickW(c)) for c in ["maroc", "cyber", "cyber", "ia", "cloud", "tech", "biz"]) if x][:5]
    return lead, ess

def ed_card(i, lang, root, big=False):
    L, LB = S[lang], LBLS[lang]
    im = img_src(i, root)
    vis = f'<span class="vis c-{E(i.get("c") or "")}">{fb_static(i, lang)}' + (f'<img src="{E(im)}" alt="" loading="lazy" referrerpolicy="no-referrer" data-f="{E(i.get("fi") or "")}" data-c="" {_FB_ON} onerror="{_FB_ERR("")}">' if im else "") + '</span>'
    meta = f'<div class="meta"><span class="src">{E(i.get("s"))}</span></div>' if i.get("s") else ""
    if big:
        return (f'<article class="lead"><a class="open" href="{E(i["u"])}" target="_blank" rel="noopener">{vis}'
                f'<span class="kicker">{E(L["top"])} · {E(LB.get(i["c"], ""))}</span><h3 class="ttl">{E(i["t"])}</h3><p>{E(i.get("r"))}</p>{meta}</a>{why_html(i, L)}</article>')
    return f'<article class="card"><a class="open" href="{E(i["u"])}" target="_blank" rel="noopener">{vis}<span class="ttl">{E(i["t"])}</span>{meta}<p>{E(i.get("r"))}</p></a></article>'

ARCH_CSS = """<style>
.page.wide{max-width:1120px}
.ed-head{display:flex;justify-content:space-between;align-items:baseline;gap:12px;flex-wrap:wrap;border-bottom:3px double var(--ink);padding-bottom:12px}
.ed-head .sub{margin:4px 0 0;color:var(--mute)}
.ed-nav{display:flex;gap:8px;flex-wrap:wrap}
.ed-nav a{font-size:14px;font-weight:600;text-decoration:none;border:1px solid var(--rule);border-radius:4px;padding:8px 12px;background:var(--panel);color:var(--ink)}
.ed-top{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:clamp(20px,3vw,40px);margin-top:24px}
.ed-top .lead .vis{aspect-ratio:16/9;margin-bottom:14px}
.ess-mini h2{font:700 14px Inter,sans-serif;text-transform:uppercase;letter-spacing:.1em;border-bottom:2px solid var(--ink);padding-bottom:8px;margin:0}
.ess-mini ol{list-style:none;margin:0;padding:0}
.ess-mini li{display:grid;grid-template-columns:34px minmax(0,1fr);gap:0 10px;border-bottom:1px solid var(--rule);padding:12px 0}
.ess-mini .n{font:600 26px/1 "Source Serif 4",serif;color:var(--red)}
.ess-mini a{font-weight:600;line-height:1.3;text-decoration:none;color:var(--ink)}
.ess-mini a:hover{text-decoration:underline}
.ess-mini .src{display:block;font:500 11px "IBM Plex Mono",monospace;color:var(--slate);margin-top:4px;text-transform:uppercase}
@media(max-width:820px){.ed-top{grid-template-columns:minmax(0,1fr)}}
.al-list{list-style:none;margin:14px 0 0;padding:0;display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr))}
.al-list li{background:var(--panel);border:1px solid var(--rule);border-radius:4px;padding:12px 14px}
.al-list a{font-weight:600;text-decoration:none;color:var(--ink);line-height:1.35}
.al-list p{margin:4px 0 0;font-size:14px;color:var(--mute)}
.months{display:flex;gap:6px;flex-wrap:wrap;margin:18px 0 6px}
.months a{font-size:14px;font-weight:600;text-decoration:none;border:1px solid var(--rule);border-radius:999px;padding:8px 14px;background:var(--panel);color:var(--ink)}
.month h2{margin:30px 0 4px}
.eds{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:22px;margin-top:14px}
.ed{display:flex;flex-direction:column;background:var(--panel);border:1px solid var(--rule);border-radius:6px;overflow:hidden;text-decoration:none;color:var(--ink)}
.ed:hover{box-shadow:0 0 0 2px var(--ink)}
.ed .edph{aspect-ratio:2/1;background:var(--chip);display:block;overflow:hidden}
.ed .edph img{width:100%;height:100%;object-fit:cover;display:block}
.ed .edph.none{aspect-ratio:auto;height:56px;display:flex;align-items:center;padding:0 16px;font-size:18px !important;border-bottom:3px solid var(--red);background:var(--ink);color:#f2f5f7;font:600 22px/1.15 "Source Serif 4",serif}
.ed .bd{padding:14px 16px 16px;display:flex;flex-direction:column;gap:6px;flex:1}
.ed .dt{font:500 12px "IBM Plex Mono",monospace;letter-spacing:.06em;text-transform:uppercase;color:var(--red)}
.ed .lt{font:600 19px/1.22 "Source Serif 4",serif}
.ed ul{margin:4px 0 0;padding-left:18px;font-size:14px;color:var(--mute);line-height:1.4}
.ed ul li{margin:3px 0}
.ed .ft{margin-top:auto;padding-top:8px;font-size:13px;color:var(--mute);display:flex;justify-content:space-between}
.ed .ft b{color:var(--red);align-self:flex-end}
.brief-k{margin:20px 0 -8px;font:500 12px "IBM Plex Mono",monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--red)}
.al-list .tg{display:inline-block;font:700 10.5px Inter,sans-serif;text-transform:uppercase;letter-spacing:.04em;background:var(--red);color:#fff;border-radius:2px;padding:2px 6px;margin:6px 4px 0 0}
.al-list .t-o{background:none;border:1px solid var(--red);color:var(--red)}.al-list .t-p{background:var(--saf);color:#10191e}
.al-list .t-y{background:#1f7a4d}.al-list .t-w{background:none;border:1px solid #b07a0c;color:#8a5d00}.al-list .t-n{background:#10191e}
.al-list p b{color:var(--ink)}
.others{margin-top:34px;border-top:3px double var(--ink);padding-top:10px}
.others summary{cursor:pointer;font:600 20px "Source Serif 4",serif;padding:8px 0}
.others h3{font:700 13px Inter,sans-serif;text-transform:uppercase;letter-spacing:.08em;margin:18px 0 6px;color:var(--red)}
.others h3 small{color:var(--mute);font-weight:500}
.oth{margin:0;padding-left:18px;columns:2 340px;column-gap:32px}
.oth li{break-inside:avoid;margin:0 0 8px;line-height:1.35}
.oth a{color:var(--ink);text-decoration:none;font-weight:500}.oth a:hover{text-decoration:underline}
.oth span{color:var(--mute);font-size:13px}
</style>"""

# ---------- instantané JSON de l'édition (une seule fois, avec les champs *_en) ----------
snapdir = os.path.join(out, "archives", "data"); os.makedirs(snapdir, exist_ok=True)
SNAP_KEYS = ("s", "t", "u", "d", "r", "c", "i", "ic", "fi", "fc", "to", "w", "q", "a", "mt") + tuple(k + "_" + l for l in TR_LANGS for k in ITEM_FIELDS)
snap = {"date": local.date().isoformat(), "heure": heure, "alerts": data.get("alerts", []),
        "items": [{k: it[k] for k in SNAP_KEYS if it.get(k)} for it in items]}
json.dump(snap, open(os.path.join(snapdir, f"{local.date().isoformat()}.json"), "w", encoding="utf-8"), ensure_ascii=False)

editions, EN_DAYS, AR_DAYS = {}, set(), set()
if mddir:
    for f in glob.glob(os.path.join(mddir, "*", "*", "????-??-??.md")):
        d = date.fromisoformat(os.path.basename(f)[:10]); its, als = parse_md(open(f, encoding="utf-8").read())
        editions[d] = (its, als)
for f in glob.glob(os.path.join(snapdir, "????-??-??.json")):
    j = json.load(open(f, encoding="utf-8")); d = date.fromisoformat(j["date"]); editions[d] = (j["items"], j.get("alerts", []))
    for _i in j["items"]: photo_fallback(_i)
    if j["items"] and sum(1 for i in j["items"] if i.get("t_en") or i.get("r_en")) >= len(j["items"]) / 2:
        EN_DAYS.add(d)   # édition disponible en anglais (au moins la moitié des articles traduits)
    if j["items"] and sum(1 for i in j["items"] if i.get("t_ar") or i.get("r_ar")) >= len(j["items"]) / 2:
        AR_DAYS.add(d)   # édition disponible en arabe
LANG_DAYS = {"en": EN_DAYS, "ar": AR_DAYS}
def has_day(lang, d): return lang == "fr" or d in LANG_DAYS[lang]

IMG_BY_URL = {i["u"]: i["i"] for its, _ in editions.values() for i in its if i.get("i")}
IMG_BY_URL.update({it["u"]: it["i"] for it in items if it.get("i")})
for its, _ in editions.values():
    for i in its:
        if not i.get("i") and i["u"] in IMG_BY_URL: i["i"] = IMG_BY_URL[i["u"]]

# ---------- agenda : événements (events.json, à côté de data.json) ----------
EVF = os.path.join(os.path.dirname(os.path.abspath(src)), "events.json")
EV = json.load(open(EVF, encoding="utf-8")) if os.path.exists(EVF) else {"events": []}
def upcoming():
    def ok(e):
        try: return date.fromisoformat(e.get("d2") or e["d1"]) >= local.date()
        except Exception: return False
    return sorted((e for e in EV.get("events", []) if ok(e)), key=lambda e: e["d1"])

def ev_when(e, lang):
    MOS = __import__("i18n").MONTHS[lang]
    a = date.fromisoformat(e["d1"]); b = date.fromisoformat(e.get("d2") or e["d1"])
    if a == b: return f"{a.day} {MOS[a.month-1]} {a.year}"
    if (a.year, a.month) == (b.year, b.month): return f"{a.day}–{b.day} {MOS[a.month-1]} {a.year}"
    return f"{a.day} {MOS[a.month-1]} – {b.day} {MOS[b.month-1]} {b.year}"

# ---------- bloc « À lire ensuite » : la partie suivante du menu, avec un aperçu de son contenu ----------
def next_block(lang, p, page):
    """p = préfixe vers la racine de la langue ; page = clé du menu de la page courante (None : pas de bloc)."""
    keys = [k for k, _ in MENU]
    if page not in keys: return ""
    nk = keys[(keys.index(page) + 1) % len(keys)]
    href = p + dict(MENU)[nk]
    N, LB = NEXT[lang], LBLS[lang]
    title, desc = N[nk]
    its = [loc_item(it, lang) for it in items]
    cat = dict((k, c) for k, _f, c in PAGES).get(nk)
    rows, count = [], ""
    if cat:
        sel = [i for i in its if i["c"] == cat]
        rows = [(i["s"], i["t"], f'{p}a/{i["id"]}.html') for i in sel[:3]]
        count = S[lang]["n_articles"].format(n=NUM(lang, "art", len(sel)))
    elif nk in ("essentiel", "une"):
        sel = [i for i in its if i.get("w")] or its
        rows = [(LB.get(i["c"], ""), i["t"], f'{p}a/{i["id"]}.html') for i in sel[:3]]
        count = N["ess_n"] if nk == "essentiel" else N["une_n"].format(n=NUM(lang, "art", len(its)))
    elif nk == "alertes":
        als = sorted((loc_alert(a, lang) for a in data.get("alerts", [])), key=lambda a: str(a.get("d", "")), reverse=True)
        als.sort(key=lambda a: (a.get("ex") not in ("active", "tentatives"), a.get("fix") != "non"))  # critiques d'abord
        for a in als[:3]:
            m = re.match(r"^(CERTFR-\S+)\s*-\s*(.*)$", a["t"])
            rows.append((m.group(1) if m else "CERT-FR", m.group(2) if m else a["t"], href))
        count = N["alerts_n"].format(n=NUM(lang, "alert", len(als))) if als else ""
    elif nk == "agenda":
        evs = upcoming()
        for e in evs[:3]:
            g = (lambda k: e.get(k + "_" + lang) or e.get(k, "")) if lang != "fr" else (lambda k: e.get(k, ""))
            rows.append((f'{ev_when(e, lang)} · {g("lieu")}', g("t"), href))
        count = N["ev_n"].format(n=NUM(lang, "ev", len(evs))) if evs else ""
    elif nk == "archives":
        days = sorted((d for d in editions if has_day(lang, d) and editions[d][0]), reverse=True)
        for d in days[:3]:
            e_its = [loc_item(i, lang) if lang != "fr" else i for i in editions[d][0]]
            lead = ed_select(e_its)[0]
            if lead: rows.append((date_long(d, lang), lead["t"], f"{p}archives/{d.isoformat()}.html"))
        count = N["eds_n"].format(n=NUM(lang, "ed", len(days)))
    lis = "".join(f'<li><a href="{E(u)}"><span class="nx-src">{E(s)}</span>{E(t)}</a></li>' for s, t, u in rows)
    return (f'<section class="band nxt" aria-label="{E(N["k"])}"><div class="wrap"><div class="nx-in{"" if rows else " solo"}">'
            f'<div class="nx-txt"><p class="nx-k">{E(N["k"])}</p><h2><a href="{E(href)}">{E(title)}</a></h2><p>{E(desc)}</p>'
            + (f'<p class="nx-n">{E(count)}</p>' if count else "")
            + f'<a class="nx-go" href="{E(href)}">{E(N["go"].format(t=title))}</a></div>'
            + (f'<ol class="nx-list">{lis}</ol>' if rows else "") + '</div></div></section>')

CRITRE = re.compile(r"critique|critical|activement exploit|actively exploit|exploitée|exploitees|exploited|exécution de code à distance|remote code execution|zero-day", re.I)
SHELLS = {}

def build(lang):
    L, LB = S[lang], LBLS[lang]
    o = LANG_OUT[lang]
    for sub in ("a", "archives"): os.makedirs(os.path.join(o, sub), exist_ok=True)
    shell = SHELLS[lang] = make_shell(lang)
    R0 = ROOT[lang]
    its = [loc_item(it, lang) for it in items]
    by_id = {x["id"]: x for x in its}
    dl = lambda d: date_long(d, lang)
    if lang != "fr":
        miss = sum(1 for it in items if not it.get("r_" + lang))
        if miss: print(f"[{lang}] {miss} articles sur {len(items)} sans résumé {'anglais' if lang == 'en' else 'arabe'} (r_{lang}) : texte français affiché", file=sys.stderr)

    # ---------- index ----------
    pay = [dict(x, i=R0 + x["i"]) if x.get("i", "").startswith("img/") else x for x in its]
    payload = {"generated": data["generated"], "items": pay, "alerts": [loc_alert(a, lang) for a in data.get("alerts", [])]}
    blob = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    t = tpl("template-v3.html")
    if lang != "fr":
        t, missing = translate_template(t, lang)
        for m_ in missing: print(f"[{lang}] gabarit : texte introuvable, reste en français : {m_[:70]!r}", file=sys.stderr)
    noon = local.hour >= 11
    for page, fname, _cat in PAGES:
        path = "" if fname == "index.html" else fname
        h1, title, desc = page_text(page, lang, dl(local))
        idx = (t.replace("__LOGO__", logo).replace("__EDN__", f"{edn:03d}").replace("__LANG__", lang)
               .replace("__MENU__", menu(lang, "", page)).replace("__PAGE__", page)
               .replace("__TITLE__", E(title)).replace("__DESC__", E(desc)).replace("__H1__", E(h1))
               .replace("__CANON__", lurl(lang, path))
               .replace("__HREFLANG__", hreflang(path)).replace("__HOME__", lurl(lang)).replace("__R__", R0)
               .replace("__LANGSW__", lang_switch(lang, R0, path))
               .replace("__DATE__", dl(local)).replace("__EDHEURE__", "13h00" if noon else "6h00").replace("__HEURE__", heure)
               .replace("__EDNAME__", L["edname_noon"] if noon else L["edname_morning"]).replace("__SITE__", SITE)
               .replace("__NEWSLETTER_ACTION__", E(NEWSLETTER_ACTION)).replace("__NEXT__", next_block(lang, "", page))
               .replace("__AV__", AV).replace("__DATA__", blob)
               .replace("/*__BANNERS__*/", banner_css(lambda k: f"body[data-page={k}] #top", R0 + "assets/frieze.svg?v=" + AV, lang)))
        open(os.path.join(o, fname), "w", encoding="utf-8").write(idx)

    # ---------- one page per article ----------
    for it in its:
        rel = "".join(f'<a class="open" href="{x["id"]}.html">{vis_static(x, LB.get(x["c"], ""), "../" + R0, lang)}<span><span class="ttl">{E(x["t"])}</span><div class="meta"><span class="src">{E(x["s"])}</span></div></span></a>'
                      for x in (by_id[k] for k in REL[it["id"]]))
        orig = f'<p class="orig" style="margin:6px 0 0">{E(L["orig"])}{E(it["to"])}</p>' if it.get("to") else ""
        page_url = f"{lurl(lang)}a/{it['id']}.html"
        ld = json.dumps({"@context": "https://schema.org", "@type": "NewsArticle", "headline": it["t"][:110],
                         "description": it.get("r", ""), "datePublished": it.get("d"), "inLanguage": lang,
                         "isBasedOn": it["u"], "publisher": {"@type": "Organization", "name": "Veille IT Maroc", "url": SITE + "/"},
                         "image": it.get("i") if str(it.get("i", "")).startswith("https://") else (SITE + "/" + it["i"] if it.get("i") else SITE + "/og.png"),
                         "mainEntityOfPage": page_url}, ensure_ascii=False).replace("</", "<\\/")
        body = f"""<p class="crumb"><a href="../">{E(L['crumb_ed'].format(d=dl(local)))}</a> › <a href="../{CAT_PAGE.get(it['c'], '')}">{E(LB.get(it['c'], ''))}</a></p>
{vis_static(it, it['s'], "../" + R0, lang)}
<span class="kicker">{E(LB.get(it['c'], ''))}</span>
<h1>{E(it['t'])}</h1>
<div class="meta"><span class="src">{E(it['s'])}</span><span>{E(fdate(it.get('d'), lang))}</span></div>
{orig}
{f'<p class="wh">{E(L["happened"])}</p>' if it.get('w') else ''}<p class="sum">{E(it.get('r'))}</p>
{why_html(it, L)}
<p style="margin:22px 0 0"><a class="go" href="{E(it['u'])}" target="_blank" rel="noopener">{E(L['read_on'].format(s=it['s']))}</a></p>
<div class="share"><a href="https://www.linkedin.com/sharing/share-offsite/?url={E(page_url)}" target="_blank" rel="noopener">{E(L['share_li'])}</a><a href="../#{it['id']}">{E(L['read_in_ed'])}</a></div>
<div class="rel"><h4>{E(L['related'])}</h4>{rel}</div>
<p class="note">{E(L['note_art'].format(s=it['s']))}</p>"""
        page = shell(f"{it['t']} | Veille IT Maroc", it.get("r") or it["t"], f"a/{it['id']}.html", body, 1, "article",
                     f'<script type="application/ld+json">{ld}</script>', cur=next((k for k, _f, c in PAGES if c == it["c"]), None))
        open(os.path.join(o, "a", it["id"] + ".html"), "w", encoding="utf-8").write(page)

    # ---------- archives : une page par édition, en style presse ----------
    root = "../" + R0
    eds = []
    days = sorted((d for d in editions if has_day(lang, d)), reverse=True)
    for k, d in enumerate(days):
        raw_its, raw_als = editions[d]
        if not raw_its: continue
        e_its = [loc_item(i, lang) if lang != "fr" else i for i in raw_its]
        als = [loc_alert(a, lang) for a in raw_als]
        lead, ess = ed_select(e_its)
        nsrc = len({i.get("s") for i in e_its if i.get("s")})
        newer = days[k-1] if k > 0 else None; older = days[k+1] if k + 1 < len(days) else None
        la, ra = ("→", "←") if lang == "ar" else ("←", "→")
        nav = (f'<a href="{newer.isoformat()}.html">{la} {E(dl(newer))}</a>' if newer else f'<a href="../">{E(L["home_ed"])}</a>') + \
              (f'<a href="{older.isoformat()}.html">{E(dl(older))} {ra}</a>' if older else "")
        used = {lead["u"]} | {i["u"] for i in ess}
        acrit = [a for a in als if a.get("ex") in ("active", "tentatives") or a.get("fix") == "non" or (not a.get("ex") and CRITRE.search(a["t"] + " " + a.get("r", "")))]
        mar = [i for i in e_its if i["c"] == "maroc" and i["u"] not in used]
        others = [i for i in e_its if i["u"] not in used and i["c"] != "maroc"]
        essl = "".join(f'<li><span class="n">{n}</span><div><a href="{E(i["u"])}" target="_blank" rel="noopener">{E(i["t"])}</a><span class="src">{E(LB.get(i["c"], ""))}{" · " + E(i["s"]) if i.get("s") else ""}</span></div></li>' for n, i in enumerate(ess, 1))
        def al_li(a):
            b = {"active": ("", L["tg_active"]), "tentatives": (" t-o", L["tg_tent"]), "poc": (" t-p", L["tg_poc"])}.get(a.get("ex"))
            f = {"oui": (" t-y", L["tg_fix"]), "partiel": (" t-w", L["tg_part"]), "non": (" t-n", L["tg_nofix"])}.get(a.get("fix"))
            tags = "".join(f'<span class="tg{x[0]}">{E(x[1])}</span>' for x in (b, f) if x)
            extra = (f'<p><b>{E(L["products"])}</b> {E(a["prod"])}</p>' if a.get("prod") else "") + (f'<p><b>{E(L["todo"])}</b> {E(a["mit"])}</p>' if a.get("mit") else "")
            return f'<li><a href="{E(a["u"])}" target="_blank" rel="noopener">{E(a["t"])}</a>{tags and "<div>" + tags + "</div>"}<p>{E(a.get("r"))}</p>{extra}</li>'
        alh = ""
        if acrit:
            alh = f'<section class="sec"><header><h2>{E(L["crit_alerts"])}</h2><span>{E(L["crit_of"].format(a=len(acrit), b=len(als)))}</span></header><ul class="al-list">' + "".join(al_li(a) for a in acrit) + "</ul></section>"
        marh = ""
        if mar:
            marh = f'<section class="sec"><header><h2>{E(L["maroc_num"])}</h2><span>{E(L["n_articles"].format(n=NUM(lang, "art", len(mar))))}</span></header><div class="grid">{"".join(ed_card(i, lang, root) for i in mar)}</div></section>'
        secs = ""
        for c, l in LB.items():
            cs = [i for i in others if i["c"] == c]
            if not cs: continue
            secs += f'<h3>{E(l)} <small>{len(cs)}</small></h3><ul class="oth">' + "".join(f'<li><a href="{E(i["u"])}" target="_blank" rel="noopener">{E(i["t"])}</a>{" <span>" + E(i["s"]) + "</span>" if i.get("s") else ""}</li>' for i in cs) + '</ul>'
        rest_al = [a for a in als if a not in acrit]
        if rest_al:
            secs += f'<h3>{E(L["other_alerts"])} <small>{len(rest_al)}</small></h3><ul class="oth">' + "".join(f'<li><a href="{E(a["u"])}" target="_blank" rel="noopener">{E(a["t"])}</a></li>' for a in rest_al) + '</ul>'
        nbrief = 1 + len(ess)
        if secs:
            secs = f'<details class="others"><summary>{E(L["other_news"].format(n=len(others)))}</summary>{secs}</details>'
        eds.append((d, lead, ess, len(e_its), len(als), nbrief, len(acrit)))
        num = f"{max(1, (d - LAUNCH).days):03d}"
        body = (f'<p class="crumb"><a href="./">{E(L["arch"])}</a> › {L['no']} {num}</p>'
                f'<div class="ed-head"><div><h1>{E(cap(dl(d)))}</h1><p class="sub">{E(L["edition_no"].format(n=num))} · {E(L["n_articles"].format(n=NUM(lang, "art", len(e_its))))} · {E(L["n_sources"].format(n=NUM(lang, "src", nsrc)))}</p></div><div class="ed-nav">{nav}</div></div>'
                f'<p class="brief-k">{E(L["brief_k"].format(n=nbrief))}</p><div class="ed-top">{ed_card(lead, lang, root, True)}<div class="ess-mini"><h2>{E(L["essential"])}</h2><ol>{essl}</ol></div></div>{alh}{marh}{secs}')
        open(os.path.join(o, "archives", f"{d.isoformat()}.html"), "w", encoding="utf-8").write(
            shell(L["ed_title"].format(d=dl(d)), L["ed_desc"].format(d=dl(d), t=lead["t"]), f"archives/{d.isoformat()}.html",
                  body, 1, extra_head=ARCH_CSS, alt=(lang != "fr" or d in EN_DAYS)).replace('<div class="page">', '<div class="page wide">', 1))

    def ed_tile(d, lead, ess, n, na, nb=6, nc=0):
        im = img_src(lead, root); num = f"{max(1, (d - LAUNCH).days):03d}"
        ph = (f'<span class="edph"><img src="{E(im)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.classList.add(\'none\');this.parentNode.textContent=\'{L['no']} {num}\'"></span>'
              if im else f'<span class="edph none">{L["no"]} {num}</span>')
        lis = "".join(f"<li>{E(i['t'])}</li>" for i in ess[:3])
        crit = (L["tile_crit1"] if nc == 1 else L["tile_critn"].format(n=nc)) if nc else ""
        return (f'<a class="ed" href="{d.isoformat()}.html">{ph}<span class="bd"><span class="dt">{E(dl(d))}</span>'
                f'<span class="lt">{E(lead["t"])}</span><ul>{lis}</ul><span class="ft"><span>{E(L["tile_brief"].format(n=nb))}{E(crit)}<br>{E(L["tile_more"].format(n=NUM(lang, "news", n - nb)))}</span><b>{E(L["tile_read"])}</b></span></span></a>')

    months = {}
    for e in eds: months.setdefault((e[0].year, e[0].month), []).append(e)
    MO = [m for m in __import__("i18n").MONTHS[lang]]
    chips = "".join(f'<a href="#m{y}-{m:02d}">{cap(MO[m-1])} {y}</a>' for (y, m) in months)
    blocks = "".join(f'<section class="month" id="m{y}-{m:02d}"><h2>{cap(MO[m-1])} {y}</h2><div class="eds">{"".join(ed_tile(*e) for e in es)}</div></section>' for (y, m), es in months.items())
    open(os.path.join(o, "archives", "index.html"), "w", encoding="utf-8").write(shell(
        L["arch_title"], L["arch_desc"], "archives/",
        f'<div class="ed-head"><div><h1>{E(L["arch_h1"])}</h1><p class="sub">{L["arch_sub"]}</p></div></div>'
        f'<nav class="months" aria-label="{E(L["months_aria"])}">{chips}</nav>{blocks}', 1, extra_head=ARCH_CSS).replace('<div class="page">', '<div class="page wide">', 1))

    # ---------- agenda : prochains événements IT (events.json, à côté de data.json) ----------
    ev, today, evs = EV, local.date(), upcoming()
    MOS = __import__("i18n").MONTHS[lang]
    MAB = (lambda m: MOS[m-1][:3]) if lang == "en" else (lambda m: MOS[m-1]) if lang == "ar" else (lambda m: ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."][m-1])
    TY = {  # type : (libellé FR, libellé EN, fond, accent, pictogramme)
        "cyber": ("Cybersécurité", "Cybersecurity", "#10191e", "#ff5a4e", "lock"), "ia": ("Intelligence artificielle", "Artificial intelligence", "#1f4e66", "#7fb6d1", "robot"),
        "telecom": ("Télécoms et mobile", "Telecoms and mobile", "#2b2f33", "#e8a317", "phone"), "salon": ("Salon tech", "Tech show", "#7d0f0a", "#f5c451", "rocket"),
        "sante": ("Santé numérique", "Digital health", "#0f5b44", "#f5c451", "nodes"), "finance": ("Finance numérique", "Digital finance", "#3a2f12", "#e8a317", "coin"),
        "transfo": ("Transformation digitale", "Digital transformation", "#2e6f8e", "#f5c451", "chart"), "dev": ("Développeurs", "Developers", "#3c4449", "#f5f1ea", "laptop"),
        "entreprise": ("Éditeurs et cloud", "Vendors and cloud", "#1c2b33", "#7fb6d1", "server")}
    GL = {"lock": '<path d="M0-30 26-20V2C26 18 14 28 0 34-14 28-26 18-26 2V-20Z"/><path class="k" d="M-9-2h18v14H-9zM-5-2v-6a5 5 0 0 1 10 0v6"/>',
          "robot": '<rect x="-22" y="-18" width="44" height="36" rx="8"/><circle class="h" cx="-9" cy="-2" r="5"/><circle class="h" cx="9" cy="-2" r="5"/><path class="o" d="M0-18v-10M-30-4v10M30-4v10"/><circle cx="0" cy="-30" r="4"/>',
          "phone": '<rect x="-16" y="-28" width="32" height="56" rx="5"/><path class="k" d="M-5 20H5"/>',
          "rocket": '<path d="M0-32c14 10 16 30 10 44H-10C-16-2-14-22 0-32z"/><circle class="h" cx="0" cy="-10" r="5"/><path d="M-10 4-20 18h10zM10 4l10 14H10z"/><path class="o" d="M-4 20l-2 10M4 20l2 10"/>',
          "nodes": '<circle cx="0" cy="0" r="9"/><circle cx="-24" cy="-18" r="6"/><circle cx="24" cy="-18" r="6"/><circle cx="-24" cy="18" r="6"/><circle cx="24" cy="18" r="6"/><path class="o" d="M-20-15-6-4M20-15 6-4M-20 15-6 4M20 15 6 4"/>',
          "coin": '<circle cx="0" cy="0" r="26"/><path class="k" d="M8-12a10 8 0 1 0 0 12 10 8 0 1 1 0 12M0-20v40" transform="translate(-4 -6) scale(.9)"/>',
          "chart": '<path d="M-22 26V8h10v18zM-5 26V-4h10v30zM12 26V-18h10v44z"/><path class="o" d="M-28 30H28M-24-6 0-22 10-14 26-30"/>',
          "laptop": '<rect x="-22" y="-22" width="44" height="30" rx="3"/><path d="M-32 12h64l-6 10h-52z"/>',
          "server": '<rect x="-24" y="-28" width="48" height="16" rx="3"/><rect x="-24" y="-8" width="48" height="16" rx="3"/><rect x="-24" y="12" width="48" height="16" rx="3"/><path class="k" d="M12-20h0M12 0h0M12 20h0" stroke-width="6"/>'}
    def g_of(e): return (lambda k: e.get(k + "_" + lang) or e.get(k, "")) if lang != "fr" else (lambda k: e.get(k, ""))
    def ty(e): return TY.get(e.get("type"), TY["salon"])
    def tyl(e):   # libellé du type d'événement dans la langue
        lf, le = ty(e)[:2]
        return le if lang == "en" else EV_TYPE_AR.get(e.get("type"), EV_TYPE_AR["salon"]) if lang == "ar" else lf
    def glyph(name, bg):
        s = GL[name].replace('class="k"', f'fill="none" stroke="{bg}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"')
        s = s.replace('class="o"', 'fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"').replace('class="h"', f'fill="{bg}"')
        return s
    def banner(e, W=480, H=240):
        """Visuel de l'événement : aplat du type, étoiles de l'identité, grande date, pictogramme du sujet."""
        a = date.fromisoformat(e["d1"]); b = date.fromisoformat(e.get("d2") or e["d1"])
        lf, le, bg, ac, gl = ty(e); h = fnv(e["t"])
        cx, cy, R = W - 70 - h % 50, H * .5 + (h >> 7) % 30 - 15, 112 + (h >> 3) % 30
        k = R * .7071; k2 = R * .55 * .7071
        star = lambda x, y, s, extra: (f'<rect x="{x-s:.1f}" y="{y-s:.1f}" width="{2*s:.1f}" height="{2*s:.1f}" {extra}/>'
                                       f'<rect x="{x-s:.1f}" y="{y-s:.1f}" width="{2*s:.1f}" height="{2*s:.1f}" transform="rotate(45 {x:.1f} {y:.1f})" {extra}/>')
        days = f"{a.day}" if a == b else (f"{a.day}–{b.day}" if a.month == b.month else f"{a.day}")
        fs = 92 if len(days) <= 2 else 70
        mon = (MAB(a.month) if a.month == b.month or a == b else f"{MAB(a.month)} – {b.day} {MAB(b.month)}").upper()
        return (f'<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="g{h}" x1="0" y1="0" x2="1" y2="1">'
                f'<stop offset="0" stop-color="{bg}"/><stop offset="1" stop-color="#10191e"/></linearGradient></defs>'
                f'<rect width="{W}" height="{H}" fill="url(#g{h})"/>'
                f'<g fill="none" stroke="#fff" stroke-opacity=".10" stroke-width="1.5">{star(cx, cy, k, "")}{star(cx, cy, k2, "")}<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{R*.28:.1f}"/></g>'
                f'<g fill="#fff" fill-opacity=".05">{star(W*.12, H*.2, 20, "")}{star(W*.42, H*.9, 14, "")}</g>'
                f'<g transform="translate({cx:.1f} {cy:.1f}) scale(1.25)" fill="#fff" fill-opacity=".92">{glyph(gl, bg)}</g>'
                f'<rect x="28" y="30" width="34" height="4" fill="{ac}"/>'
                f'<text x="28" y="58" fill="#fff" fill-opacity=".8" font-family="IBM Plex Mono,ui-monospace,monospace" font-size="13" font-weight="500" letter-spacing="1.6">{E(tyl(e).upper())}</text>'
                f'<text x="24" y="{H-58}" fill="#fff" font-family="Source Serif 4,Georgia,serif" font-size="{fs}" font-weight="600">{E(days)}</text>'
                f'<text x="28" y="{H-28}" fill="{ac}" font-family="IBM Plex Mono,ui-monospace,monospace" font-size="16" font-weight="500" letter-spacing="2">{E(mon)} {b.year}</text></svg>')
    def countdown(e):
        a = date.fromisoformat(e["d1"]); n = (a - today).days
        if n <= 0: return L["ag_now"], "now"
        if n == 1: return L["ag_tomorrow"], "soon"
        if n <= 60: return L["ag_in_d"].format(n=NUM(lang, "day", n)), "soon" if n <= 14 else ""
        return L["ag_in_m"].format(n=NUM(lang, "month", round(n / 30.4))), ""
    def ics(e):
        g = g_of(e); a = date.fromisoformat(e["d1"]); b = date.fromisoformat(e.get("d2") or e["d1"]) + timedelta(days=1)
        q = lambda s: str(s).replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", " ")
        txt = "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Veille IT Maroc//Agenda//FR", "BEGIN:VEVENT",
                           f"UID:{b36(fnv(e['t'] + e['d1']))}@veilleitmaroc", f"DTSTAMP:{today.strftime('%Y%m%d')}T000000Z",
                           f"DTSTART;VALUE=DATE:{a.strftime('%Y%m%d')}", f"DTEND;VALUE=DATE:{b.strftime('%Y%m%d')}",
                           f"SUMMARY:{q(g('t'))}", f"LOCATION:{q(g('lieu'))}", f"DESCRIPTION:{q(g('r') + ' ' + e['u'])}", f"URL:{e['u']}",
                           "END:VEVENT", "END:VCALENDAR", ""])
        from urllib.parse import quote
        return "data:text/calendar;charset=utf-8," + quote(txt), re.sub(r"[^a-z0-9]+", "-", norm(g("t"))).strip("-") + ".ics"
    PIN = '<svg viewBox="0 0 24 24" width="14" height="14" aria-hidden="true"><path fill="currentColor" d="M12 2a7 7 0 0 0-7 7c0 5 7 13 7 13s7-8 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6a2.5 2.5 0 0 1 0 5.5z"/></svg>'
    def ev_card(e, hero=False):
        g = g_of(e); cd, cls = countdown(e); href, fn = ics(e)
        tag = f'<span class="evtag">{E(L["ag_ma_tag"])}</span>' if e.get("maroc") else ""
        im = e.get("img") or {}
        vis = banner(e, 640 if hero else 480, 340 if hero else 240)
        cred = ""
        if im.get("src"):
            a = date.fromisoformat(e["d1"]); b = date.fromisoformat(e.get("d2") or e["d1"])
            days = f"{a.day}" if a == b else (f"{a.day}–{b.day}" if a.month == b.month else f"{a.day} {MAB(a.month)} – {b.day}")
            mon = f"{MAB(b.month)} {b.year}".upper()
            lf, le, bg, ac, gl = ty(e)
            big = im["src"].replace("/960px-", "/1280px-")
            vis = (f'{vis}<img src="{E(im["src"])}" srcset="{E(im["src"])} 960w, {E(big)} 1280w" sizes="{"(max-width:820px) 100vw, 640px" if hero else "(max-width:700px) 100vw, 380px"}" '
                   f'alt="{E(im.get("alt_" + lang if lang != "fr" else "alt") or im.get("alt", ""))}" loading="{"eager" if hero else "lazy"}" decoding="async" referrerpolicy="no-referrer" onerror="this.remove()">'
                   f'<span class="evsh"></span><span class="evty" style="background:{bg}">{E(tyl(e))}</span>'
                   f'<span class="evdt"><b>{E(days)}</b><i style="color:{ac}">{E(mon)}</i></span>')
            alt = im.get("alt_" + lang if lang != "fr" else "alt") or im.get("alt", "")
            cred = (f'<p class="evcr">{E(L["ag_photo"])} <a href="{E(im.get("page", ""))}" target="_blank" rel="noopener">{E(alt)}</a>'
                    f' · {E(im.get("by", ""))}, {E(im.get("lic", ""))}, Wikimedia Commons</p>')
        return (f'<article class="evc{" hero" if hero else ""}{" ph" if im.get("src") else ""}" id="e-{b36(fnv(e["t"]))}"><a class="evv" href="{E(e["u"])}" target="_blank" rel="noopener">{vis}</a>'
                f'<div class="evb">{"<p class=evk>" + E(L["ag_next"]) + "</p>" if hero else ""}'
                f'<div class="evm"><span class="evcd {cls}">{E(cd)}</span>{tag}</div>'
                f'<h3><a href="{E(e["u"])}" target="_blank" rel="noopener">{E(g("t"))}</a></h3>'
                f'<p class="evw">{E(ev_when(e, lang))}</p><p class="evp">{PIN} {E(g("lieu"))}</p><p class="evr">{E(g("r"))}</p>'
                f'<div class="eva"><a class="evgo" href="{E(e["u"])}" target="_blank" rel="noopener">{E(L["ag_site"])}</a>'
                f'<a class="evcal" href="{E(href)}" download="{E(fn)}">{E(L["ag_cal"])}</a></div>{cred}</div></article>')
    def ev_sec(sid, title, sub, lst):
        return (f'<section class="evs" id="{sid}"><header><div><h2>{E(title)} <small>{len(lst)}</small></h2><p>{E(sub)}</p></div></header>'
                + (f'<div class="evgrid">{"".join(ev_card(e) for e in lst)}</div>' if lst else f'<p class="sub">{E(L["ag_none"])}</p>') + '</section>')
    upd = ev.get("updated") or today.isoformat()
    nxt = next((e for e in evs if date.fromisoformat(e["d1"]) >= today), evs[0] if evs else None)
    rest = [e for e in evs if e is not nxt]
    ma, it_ = [e for e in rest if e.get("maroc")], [e for e in rest if not e.get("maroc")]
    months = {}
    for e in evs: months.setdefault(e["d1"][:7], []).append(e)
    chips = "".join(f'<a href="#e-{b36(fnv(es[0]["t"]))}">{E(cap(MOS[int(k[5:])-1]))} {k[:4]} <b>{len(es)}</b></a>' for k, es in months.items())
    ag_css = """<style>
.page.ag{max-width:1180px}
.ag-hero{margin:calc(-1*clamp(22px,3.4vw,48px)) calc(50% - 50vw) 0;padding:clamp(30px,4vw,56px) max(5vw,16px)}
.ag-hero .in{max-width:1180px;margin:0 auto}
.ag-hero .k{margin:0 0 8px;font:500 12.5px "IBM Plex Mono",monospace;letter-spacing:.1em;text-transform:uppercase;color:#e8a317}
.ag-hero h1{color:#fff;margin:0}.ag-hero .sub{color:#a3b0b8;margin:10px 0 0}
.ag-stats{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.ag-stats span{font:600 13px Inter,sans-serif;border:1px solid rgba(255,255,255,.22);border-radius:999px;padding:7px 12px;color:#f2f5f7;background:rgba(16,25,30,.6)}
.ag-months{display:flex;gap:6px;flex-wrap:wrap;margin:16px 0 0}
.ag-months a{font:600 13px Inter,sans-serif;text-decoration:none;color:#f2f5f7;border-radius:4px;padding:7px 10px;background:rgba(255,255,255,.08)}
.ag-months a:hover{background:#d0110a}.ag-months b{color:#e8a317;font-weight:600;margin-left:4px}
.evc{display:flex;flex-direction:column;background:var(--panel);border:1px solid var(--rule);border-radius:8px;overflow:hidden;transition:box-shadow .2s,transform .2s}
.evc:hover{box-shadow:0 10px 30px rgba(16,25,30,.14);transform:translateY(-2px)}
.evv{display:block;aspect-ratio:2/1;overflow:hidden;background:#10191e}.evv svg{width:100%;height:100%;display:block}
.evv{position:relative}.evv img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .5s}
.evc:hover .evv img{transform:scale(1.04)}
.evsh{position:absolute;inset:0;background:linear-gradient(180deg,rgba(16,25,30,.35) 0,rgba(16,25,30,0) 35%,rgba(16,25,30,0) 50%,rgba(16,25,30,.85) 100%)}
.ph .evv svg{visibility:hidden}.ph .evv:not(:has(img)) svg{visibility:visible}.ph .evv:not(:has(img)) .evsh,.ph .evv:not(:has(img)) .evty,.ph .evv:not(:has(img)) .evdt{display:none}
.evty{position:absolute;top:14px;left:14px;font:600 11.5px "IBM Plex Mono",monospace;letter-spacing:.1em;text-transform:uppercase;color:#fff;padding:5px 9px;border-radius:3px;box-shadow:0 2px 8px rgba(0,0,0,.25)}
.evdt{position:absolute;left:16px;bottom:12px;color:#fff;display:flex;align-items:baseline;gap:10px;text-shadow:0 2px 12px rgba(0,0,0,.5)}
.evdt b{font:600 46px/1 "Source Serif 4",Georgia,serif}.evdt i{font:500 14px "IBM Plex Mono",monospace;font-style:normal;letter-spacing:.12em}
.hero .evdt b{font-size:72px}.hero .evdt i{font-size:17px}
.evcr{margin:12px 0 0;font-size:11.5px;color:var(--mute);line-height:1.4}.evcr a{color:inherit}
.evb{padding:16px 18px 18px;display:flex;flex-direction:column;flex:1}
.evm{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.evcd{font:700 11.5px Inter,sans-serif;letter-spacing:.05em;text-transform:uppercase;border-radius:3px;padding:4px 8px;background:var(--chip);color:var(--ink)}
.evcd.soon{background:#e8a317;color:#10191e}.evcd.now{background:#d0110a;color:#fff}
.evtag{font:700 11.5px Inter,sans-serif;letter-spacing:.05em;text-transform:uppercase;border-radius:3px;padding:4px 8px;background:#0f5b44;color:#fff}
.evc h3{font-size:22px;line-height:1.22;margin:10px 0 4px}.evc h3 a{text-decoration:none;color:var(--ink)}.evc h3 a:hover{text-decoration:underline}
.evw{margin:0;font:500 12.5px "IBM Plex Mono",monospace;letter-spacing:.03em;text-transform:uppercase;color:var(--red)}
.evp{margin:4px 0 0;font-size:14px;color:var(--slate);display:flex;gap:4px;align-items:center}
.evr{margin:10px 0 0;font-size:15px;color:var(--mute)}
.eva{display:flex;gap:8px;flex-wrap:wrap;margin-top:auto;padding-top:14px}
.eva a{font:600 14px Inter,sans-serif;text-decoration:none;border-radius:4px;padding:9px 12px;min-height:40px;display:inline-flex;align-items:center}
.evgo{background:#d0110a;color:#fff}.evgo:hover{filter:brightness(1.08)}
.evcal{border:1px solid var(--rule);color:var(--ink);background:var(--bg)}.evcal:hover{border-color:var(--ink)}
.evc.hero{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);margin-top:30px;border-top:4px solid #d0110a}
.evc.hero .evv{aspect-ratio:auto;height:100%;min-height:300px}.evc.hero .evb{padding:28px 30px}
.evc.hero h3{font-size:clamp(28px,3vw,40px);line-height:1.08}.evc.hero .evr{font-size:17px}
.evk{margin:0 0 10px;font:500 12px "IBM Plex Mono",monospace;letter-spacing:.1em;text-transform:uppercase;color:var(--red)}
.evs{margin-top:44px}
.evs header{border-bottom:3px double var(--ink);padding-bottom:10px;margin-bottom:20px}
.evs h2 small{font:600 14px Inter,sans-serif;color:var(--mute);margin-left:6px}.evs header p{margin:4px 0 0;color:var(--mute);font-size:15px}
.evgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:24px}
.ag-note{font-size:13px;color:var(--mute);margin-top:30px}
@media(max-width:820px){.evc.hero{display:flex}.evc.hero .evv{min-height:0;aspect-ratio:2/1}}
</style>"""
    stats = L["ag_stats"].format(n=NUM(lang, "ev", len(evs)), m=sum(1 for e in evs if e.get("maroc")), i=sum(1 for e in evs if not e.get("maroc")))
    body = (f'<div class="ag-hero brandband ph-agenda"><div class="in"><p class="k">{E(L["ag_k"])}</p><h1>{E(L["ag_h1"])}</h1>'
            f'<p class="sub">{E(L["ag_sub"].format(d=date_short(upd, lang)))}</p><div class="ag-stats"><span>{E(stats)}</span></div>'
            f'<nav class="ag-months" aria-label="{E(L["ag_months"])}">{chips}</nav></div></div>'
            + (ev_card(nxt, True) if nxt else "")
            + ev_sec("maroc", L["ag_ma"], L["ag_ma_sub"], ma) + ev_sec("international", L["ag_int"], L["ag_int_sub"], it_)
            + f'<p class="ag-note">{L["ag_note"]}</p>')
    open(os.path.join(o, "agenda.html"), "w", encoding="utf-8").write(
        shell(L["ag_title"], L["ag_desc"], "agenda.html", body, 0, extra_head=ag_css).replace('<div class="page">', '<div class="page ag">', 1))
    if lang == "fr": print(f"[agenda] {len(evs)} événements à venir affichés")

    # ---------- about / contact ----------
    suffix = ".part.html" if lang == "fr" else f".part.{lang}.html"
    for name, title, desc in [("a-propos.html", L["about_title"], L["about_desc"]), ("contact.html", L["contact_title"], L["contact_desc"])]:
        open(os.path.join(o, name), "w", encoding="utf-8").write(shell(title, desc, name, tpl(name.replace(".html", suffix)), 0))

    # ---------- RSS ----------
    def rfc(s):
        try: return datetime.fromisoformat(str(s).replace("Z", "+00:00")).strftime("%a, %d %b %Y %H:%M:%S +0000")
        except Exception: return ""
    open(os.path.join(o, "feed.xml"), "w", encoding="utf-8").write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Veille IT Maroc</title>'
        f'<link>{lurl(lang)}</link><description>{E(L["feed_desc"])}</description><language>{lang}</language>' +
        "".join(f"<item><title>{E(it['t'])}</title><link>{lurl(lang)}a/{it['id']}.html</link><guid>{lurl(lang)}a/{it['id']}.html</guid>"
                f"<pubDate>{rfc(it.get('d'))}</pubDate><description>{E(it.get('r'))}</description></item>" for it in its[:50]) +
        "</channel></rss>\n")
    return eds

EDS = {lang: build(lang) for lang in ("fr", "en", "ar")}
eds = EDS["fr"]

# ---------- page Alertes de sécurité (site/alertes/ et site/en/alertes/) ----------
try:
    import build_alertes
    build_alertes.run(data, out, SHELLS["fr"], SITE, local.date(), network=os.environ.get("VIM_OFFLINE") != "1",
                      extra={l: (LANG_OUT[l], SHELLS[l]) for l in TR_LANGS})
except Exception as exc:
    print(f"[alertes] ÉCHEC de la page Alertes : {exc!r}", file=sys.stderr)
    if os.environ.get("VIM_STRICT") == "1": raise

# ---------- sitemap (avec les versions anglaises : xhtml:link hreflang), robots ----------
paths = [""] + [f for _, f, _c in PAGES if f != "index.html"] + ["alertes/", "agenda.html", "archives/", "a-propos.html", "contact.html"]
paths += [f"archives/{d.isoformat()}.html" for d, *_ in eds] + [f"a/{it['id']}.html" for it in items]
def sm_entry(u, path, n, both):
    alt = ("".join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{E(lurl(l, path))}"/>' for h, l in (("fr", "fr"), ("en", "en"), ("ar", "ar"), ("x-default", "fr")))
           if both else "")
    return f"  <url><loc>{E(u)}</loc>{alt}" + (f"<lastmod>{gen.date().isoformat()}</lastmod><changefreq>hourly</changefreq>" if n < len(PAGES) + 2 else "") + "</url>\n"
sm = []
for n, path in enumerate(paths):
    both = not path.startswith("archives/2") or date.fromisoformat(path[9:19]) in EN_DAYS
    sm.append(sm_entry(lurl("fr", path), path, n, both))
    if both: sm.append(sm_entry(lurl("en", path), path, n, both))
    if not path.startswith("archives/2") or date.fromisoformat(path[9:19]) in AR_DAYS: sm.append(sm_entry(lurl("ar", path), path, n, both))
open(os.path.join(out, "sitemap.xml"), "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' +
    "".join(sm) + "</urlset>\n")
open(os.path.join(out, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"OK : {len(items)} articles, {len(data.get('alerts', []))} alertes, {len(eds)} éditions archivées ({len(EDS['en'])} en anglais, {len(EDS['ar'])} en arabe) -> {out}")

# ---------- newsletter : e-mail du jour (site/newsletter/), envoyé par GitHub Actions via Brevo ----------
if os.path.exists(os.path.join(HERE, "build_nl.py")):
    import subprocess
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "build_nl.py"), src, out], check=False)
