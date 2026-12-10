"""Textes du site en français et en anglais (Veille IT Maroc).

- S[lang][clé] : textes de l'interface des pages statiques (articles, archives, À propos, alertes).
- LBL, MT : rubriques et thèmes du Maroc.
- TPL_EN : traduction de template-v3.html (page d'accueil), appliquée au gabarit français
  par remplacement exact. Si une phrase française du gabarit change, ajouter la paire ici :
  build_v3.py signale les paires qui ne trouvent plus leur texte (« [en] gabarit : … »).
- loc(obj, champs, lang) : en anglais, remplace chaque champ par sa version « _en » si elle existe.
"""
from datetime import date
from i18n_ar import (MONTHS_AR, DAYS_AR, LBL_AR, MENU_LBL_AR, NEXT_AR, S_AR, TPL_AR_MAP, TPL_AR_PRE,
                     page_text_ar)

LANGS = ("fr", "en", "ar")
OG_LOCALE = {"fr": "fr_MA", "en": "en_GB", "ar": "ar_MA"}

MONTHS = {
    "fr": ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "ar": MONTHS_AR,
}
DAYS = {
    "fr": ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"],
    "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    "ar": DAYS_AR,
}


def date_long(d, lang):
    """mercredi 9 décembre 2026 / Wednesday 9 December 2026"""
    return f"{DAYS[lang][d.weekday()]} {d.day} {MONTHS[lang][d.month - 1]} {d.year}"


def date_short(s, lang):
    """'2026-12-09' -> 9 décembre 2026 / 9 December 2026 ('' si invalide)"""
    try:
        d = s if isinstance(s, date) else date.fromisoformat(str(s)[:10])
        return f"{d.day} {MONTHS[lang][d.month - 1]} {d.year}"
    except Exception:
        return ""


def cap(s):
    return s[:1].upper() + s[1:]


LBL = {
    "fr": {"maroc": "Maroc", "cyber": "Cybersécurité", "ia": "IA et données", "cloud": "Cloud et infrastructure",
           "biz": "Business et marché", "tech": "Produits et tech"},
    "en": {"maroc": "Morocco", "cyber": "Cybersecurity", "ia": "AI and data", "cloud": "Cloud and infrastructure",
           "biz": "Business and market", "tech": "Products and tech"},
    "ar": LBL_AR,
}

# Menu principal, identique sur toutes les pages : (clé, lien relatif à la racine de la langue).
# Chaque rubrique a sa propre page : une page = une partie du menu.
MENU = [("une", "./"), ("alertes", "alertes/"), ("essentiel", "essentiel.html"), ("maroc", "maroc.html"),
        ("cyber", "cyber.html"), ("ia", "ia.html"), ("cloud", "cloud.html"), ("business", "business.html"),
        ("tech", "tech.html"), ("agenda", "agenda.html"), ("archives", "archives/"), ("about", "a-propos.html")]
MENU_LBL = {
    "fr": {"une": "À la une", "alertes": "Alertes", "essentiel": "L'essentiel", "maroc": "Maroc", "cyber": "Cyber",
           "ia": "IA", "cloud": "Cloud", "business": "Business", "tech": "Tech", "agenda": "Agenda", "archives": "Archives", "about": "À propos"},
    "en": {"une": "Top story", "alertes": "Alerts", "essentiel": "Key points", "maroc": "Morocco", "cyber": "Cyber",
           "ia": "AI", "cloud": "Cloud", "business": "Business", "tech": "Tech", "agenda": "Events", "archives": "Archives", "about": "About"},
    "ar": MENU_LBL_AR,
}
# Pages construites à partir de template-v3.html : clé du menu -> (fichier, rubrique d'articles ou None)
PAGES = [("une", "index.html", None), ("essentiel", "essentiel.html", None), ("maroc", "maroc.html", "maroc"),
         ("cyber", "cyber.html", "cyber"), ("ia", "ia.html", "ia"), ("cloud", "cloud.html", "cloud"),
         ("business", "business.html", "biz"), ("tech", "tech.html", "tech")]
CAT_PAGE = {c: f for _, f, c in PAGES if c}   # rubrique -> page

# Bloc « À lire ensuite » (bas de page) : titre et présentation de chaque partie du menu
NEXT = {
    "fr": {"k": "À lire ensuite", "go": "Aller à : {t} →", "alerts_n": "{n} alertes CERT-FR dans l'édition du jour",
           "ev_n": "{n} événements à venir", "ess_n": "5 points · lecture 3 min", "eds_n": "{n} éditions",
           "une_n": "{n} articles aujourd'hui",
           "une": ("À la une", "L'article à la une et les actus à suivre aujourd'hui."),
           "alertes": ("Alertes de sécurité", "Les failles exploitées et les vulnérabilités critiques à corriger en priorité."),
           "essentiel": ("L'essentiel en 5 points", "Les actualités à retenir aujourd'hui, et pourquoi elles comptent pour un RSI."),
           "maroc": ("Maroc numérique", "DGSSI, télécoms, datacenters, investissements IT et transformation numérique au Maroc."),
           "cyber": ("Cybersécurité", "Failles, attaques, fuites de données et identité."),
           "ia": ("IA et données", "Modèles, agents et usages de l'IA en entreprise."),
           "cloud": ("Cloud et infrastructure", "Cloud, datacenters, matériel, systèmes et réseaux."),
           "business": ("Business et marché", "Levées de fonds, rachats, marché IT et régulation."),
           "tech": ("Produits et tech", "Logiciels, produits et tech grand public."),
           "agenda": ("Prochains événements IT", "Les prochains salons et conférences IT au Maroc et dans le monde."),
           "archives": ("Les éditions", "Toutes les éditions précédentes, jour par jour."),
           "about": ("À propos", "Qui est derrière Veille IT Maroc, la méthode et les sources.")},
    "en": {"k": "Read next", "go": "Go to {t} →", "alerts_n": "{n} CERT-FR alerts in today's edition",
           "ev_n": "{n} upcoming events", "ess_n": "5 points · 3 min read", "eds_n": "{n} editions",
           "une_n": "{n} articles today",
           "une": ("Top story", "Today's top story and the stories to follow."),
           "alertes": ("Security alerts", "Exploited flaws and critical vulnerabilities to patch first."),
           "essentiel": ("5 things to know", "Today's key stories, and why they matter to an IT manager."),
           "maroc": ("Digital Morocco", "DGSSI, telecoms, data centres, IT investment and digital transformation in Morocco."),
           "cyber": ("Cybersecurity", "Flaws, attacks, data leaks and identity."),
           "ia": ("AI and data", "Models, agents and AI in the enterprise."),
           "cloud": ("Cloud and infrastructure", "Cloud, data centres, hardware, systems and networks."),
           "business": ("Business and market", "Funding, acquisitions, the IT market and regulation."),
           "tech": ("Products and tech", "Software, products and consumer tech."),
           "agenda": ("Upcoming IT events", "The next IT shows and conferences in Morocco and worldwide."),
           "archives": ("Editions", "Every past edition, day by day."),
           "about": ("About", "Who is behind Veille IT Maroc, the method and the sources.")},
}


def page_text(page, lang, d):
    """(h1, <title>, description) d'une page du menu ; d = date longue de l'édition."""
    fr = lang == "fr"
    if lang == "ar":
        cat = dict((k, c) for k, _, c in PAGES).get(page)
        return page_text_ar(page, d, LBL["ar"].get(cat))
    if page == "une":
        return ((f"Les actualités IT et cyber du {d}", f"Veille IT Maroc : l'actu IT et cyber du {d}",
                 "L'essentiel IT et cyber du Maroc, au quotidien : alertes de sécurité, IA, cloud, marché IT, résumés en français.")
                if fr else
                (f"IT and cyber news for {d}", f"Veille IT Maroc: IT and cyber news for {d}",
                 "Morocco's IT and cyber essentials, every day: security alerts, AI, cloud and the IT market, summarised in English."))
    if page == "essentiel":
        return (("L'essentiel en 5 points", f"L'essentiel en 5 points du {d} | Veille IT Maroc",
                 f"Les 5 actualités IT et cyber à retenir du {d}, et pourquoi elles comptent.")
                if fr else
                ("5 things to know", f"5 things to know, {d} | Veille IT Maroc",
                 f"The 5 IT and cyber stories to remember from {d}, and why they matter."))
    if page == "maroc":
        return (("Maroc numérique", f"Maroc numérique : l'actu du {d} | Veille IT Maroc",
                 f"DGSSI, télécoms, datacenters, investissements IT et transformation numérique au Maroc : l'actualité du {d}.")
                if fr else
                ("Digital Morocco", f"Digital Morocco: news for {d} | Veille IT Maroc",
                 f"DGSSI, telecoms, data centres, IT investment and digital transformation in Morocco: news for {d}."))
    cat = dict((k, c) for k, _, c in PAGES)[page]
    l = LBL[lang][cat]
    return ((l, f"{l} : l'actu du {d} | Veille IT Maroc", f"{l} : toutes les actualités du {d}, résumées en français.")
            if fr else
            (l, f"{l}: news for {d} | Veille IT Maroc", f"{l}: all the news for {d}, summarised in English."))


ITEM_FIELDS = ("t", "r", "w", "q", "a")
ALERT_FIELDS = ("t", "r", "prod", "ext", "fixt", "mit", "st")


def loc(obj, fields, lang):
    """Copie de obj avec, en anglais, chaque champ remplacé par sa version _en (repli : texte français)."""
    o = dict(obj)
    if lang != "fr":
        for k in fields:
            if o.get(k + "_" + lang):
                o[k] = o[k + "_" + lang]
    return o


S = {
    "fr": {
        "home_aria": "Veille IT Maroc, accueil",
        "nav_today": "L'édition du jour", "nav_alerts": "Alertes", "nav_archives": "Archives",
        "nav_about": "À propos", "nav_contact": "Contact",
        "foot_tag": "L'essentiel IT &amp; cyber du Maroc, mis à jour en continu.",
        "foot_today": "Édition du jour", "foot_alerts": "Alertes de sécurité", "foot_archives": "Éditions précédentes",
        "foot_about": "À propos", "foot_contact": "Contact et suggestions",
        "lang_aria": "Langue",
        "why": "Pourquoi c'est important", "who": "Qui est concerné", "action": "Action recommandée",
        "orig": "Titre original : ", "happened": "Ce qui s'est passé",
        "read_on": "Lire l'article complet sur {s} ↗", "share_li": "Partager sur LinkedIn",
        "read_in_ed": "Lire dans l'édition du jour", "related": "À lire aussi",
        "note_art": "Titre et résumé rédigés par Veille IT Maroc à partir de l'article de {s}, qui fait foi.",
        "crumb_ed": "Édition du {d}", "photo": "Photo : ",
        "time_fmt": "{d}, {h}h{m:02d}", "no": "N°",
        # archives
        "arch": "Archives", "home_ed": "← Édition du jour", "edition_no": "Édition N° {n}",
        "n_articles": "{n} articles", "n_sources": "{n} sources",
        "brief_k": "Le brief · {n} actus essentielles", "essential": "L'essentiel", "top": "À la une",
        "crit_alerts": "Alertes critiques", "crit_of": "{a} sur {b} alertes CERT-FR",
        "maroc_num": "Maroc numérique", "other_alerts": "Autres alertes CERT-FR",
        "other_news": "Autres actualités de l'édition ({n})",
        "tg_active": "Exploitée activement", "tg_tent": "Tentatives d'exploitation", "tg_poc": "Preuve de concept",
        "tg_fix": "Correctif disponible", "tg_part": "Correctif partiel", "tg_nofix": "Pas de correctif",
        "products": "Produits :", "todo": "À faire :",
        "ed_title": "Édition du {d} | Veille IT Maroc", "ed_desc": "Les actualités IT et cyber du {d} : {t}",
        "tile_brief": "Le brief : {n} actus", "tile_crit1": " · 1 alerte critique", "tile_critn": " · {n} alertes critiques",
        "tile_more": "+ {n} autres actualités", "tile_read": "Lire l'édition →",
        "arch_title": "Les éditions | Veille IT Maroc", "arch_desc": "Toutes les éditions de Veille IT Maroc, jour par jour.",
        "arch_h1": "Les éditions",
        "arch_sub": "Chaque jour depuis le 2 décembre 2026 : l'article à la une et l'essentiel. L'édition du jour est sur la <a href=\"../\">page d'accueil</a>.",
        "months_aria": "Mois",
        # pages
        "about_title": "À propos | Veille IT Maroc", "about_desc": "Qui est derrière Veille IT Maroc, la méthode et les sources.",
        "contact_title": "Contact et suggestions | Veille IT Maroc",
        "contact_desc": "Contacter Veille IT Maroc : proposer une source, signaler une actualité ou une erreur.",
        "feed_desc": "L'essentiel IT et cyber du Maroc, au quotidien.",
        "edname_noon": "L'édition de midi", "edname_morning": "Le brief du matin",
        # agenda
        "ag_title": "Prochains événements IT | Veille IT Maroc",
        "ag_desc": "Les prochains événements IT, cybersécurité et IA au Maroc, et les grands rendez-vous internationaux.",
        "ag_h1": "Prochains événements IT", "ag_sub": "Au Maroc et les grands rendez-vous internationaux · mis à jour le {d}",
        "ag_ma": "Au Maroc", "ag_int": "International", "ag_now": "En cours", "ag_site": "Site officiel ↗",
        "ag_none": "Aucun événement annoncé pour le moment.",
        "ag_k": "Agenda IT · Maroc et international", "ag_next": "Prochain rendez-vous", "ag_cal": "Ajouter au calendrier", "ag_photo": "Photo :",
        "ag_today": "Aujourd'hui", "ag_tomorrow": "Demain", "ag_in_d": "Dans {n} jours", "ag_in_m": "Dans {n} mois",
        "ag_stats": "{n} événements · {m} au Maroc · {i} à l'international", "ag_months": "Par mois", "ag_ma_tag": "Maroc",
        "ag_ma_sub": "Salons, conférences et rencontres IT organisés au Maroc", "ag_int_sub": "Les grands rendez-vous mondiaux à suivre depuis le Maroc",
        "ag_days": "jours", "ag_day": "jour",
        "ag_note": "Dates et lieux relevés sur le site de l'organisateur ou dans la presse : vérifiez-les sur le site officiel avant de vous déplacer. Un événement à signaler ? <a href=\"contact.html\">Écrivez-nous</a>.",
    },
    "en": {
        "home_aria": "Veille IT Maroc, home",
        "nav_today": "Today's edition", "nav_alerts": "Alerts", "nav_archives": "Archives",
        "nav_about": "About", "nav_contact": "Contact",
        "foot_tag": "Morocco's IT &amp; cyber essentials, updated throughout the day.",
        "foot_today": "Today's edition", "foot_alerts": "Security alerts", "foot_archives": "Past editions",
        "foot_about": "About", "foot_contact": "Contact and suggestions",
        "lang_aria": "Language",
        "why": "Why it matters", "who": "Who is affected", "action": "Recommended action",
        "orig": "Original title: ", "happened": "What happened",
        "read_on": "Read the full article on {s} ↗", "share_li": "Share on LinkedIn",
        "read_in_ed": "Read in today's edition", "related": "Related",
        "note_art": "Headline and summary written by Veille IT Maroc from the {s} article, which is the reference.",
        "crumb_ed": "Edition of {d}", "photo": "Photo: ",
        "time_fmt": "{d}, {h}:{m:02d}", "no": "No.",
        "arch": "Archives", "home_ed": "← Today's edition", "edition_no": "Edition No. {n}",
        "n_articles": "{n} articles", "n_sources": "{n} sources",
        "brief_k": "The brief · {n} key stories", "essential": "Key points", "top": "Top story",
        "crit_alerts": "Critical alerts", "crit_of": "{a} of {b} CERT-FR alerts",
        "maroc_num": "Digital Morocco", "other_alerts": "Other CERT-FR alerts",
        "other_news": "More news from this edition ({n})",
        "tg_active": "Actively exploited", "tg_tent": "Exploitation attempts", "tg_poc": "Proof of concept",
        "tg_fix": "Patch available", "tg_part": "Partial patch", "tg_nofix": "No patch",
        "products": "Products:", "todo": "What to do:",
        "ed_title": "Edition of {d} | Veille IT Maroc", "ed_desc": "IT and cyber news for {d}: {t}",
        "tile_brief": "The brief: {n} stories", "tile_crit1": " · 1 critical alert", "tile_critn": " · {n} critical alerts",
        "tile_more": "+ {n} more stories", "tile_read": "Read the edition →",
        "arch_title": "Editions | Veille IT Maroc", "arch_desc": "Every edition of Veille IT Maroc, day by day.",
        "arch_h1": "Editions",
        "arch_sub": "Every day: the top story and the key points. Today's edition is on the <a href=\"../\">home page</a>. The English edition started on 9 December 2026; <a href=\"../../archives/\">earlier editions are available in French</a>.",
        "months_aria": "Months",
        "about_title": "About | Veille IT Maroc", "about_desc": "Who is behind Veille IT Maroc, the method and the sources.",
        "contact_title": "Contact and suggestions | Veille IT Maroc",
        "contact_desc": "Contact Veille IT Maroc: suggest a source, report a story or an error.",
        "feed_desc": "Morocco's IT and cyber essentials, every day.",
        "edname_noon": "Midday edition", "edname_morning": "Morning brief",
        "ag_title": "Upcoming IT events | Veille IT Maroc",
        "ag_desc": "Upcoming IT, cybersecurity and AI events in Morocco, and the major international ones.",
        "ag_h1": "Upcoming IT events", "ag_sub": "In Morocco and the major international events · updated on {d}",
        "ag_ma": "In Morocco", "ag_int": "International", "ag_now": "Happening now", "ag_site": "Official site ↗",
        "ag_none": "No events announced yet.",
        "ag_k": "IT events · Morocco and worldwide", "ag_next": "Next event", "ag_cal": "Add to calendar", "ag_photo": "Photo:",
        "ag_today": "Today", "ag_tomorrow": "Tomorrow", "ag_in_d": "In {n} days", "ag_in_m": "In {n} months",
        "ag_stats": "{n} events · {m} in Morocco · {i} worldwide", "ag_months": "By month", "ag_ma_tag": "Morocco",
        "ag_ma_sub": "IT shows, conferences and meetups held in Morocco", "ag_int_sub": "The major global events to follow from Morocco",
        "ag_days": "days", "ag_day": "day",
        "ag_note": "Dates and venues come from the organiser's website or the press: check the official site before you travel. Know an event we should list? <a href=\"contact.html\">Let us know</a>.",
    },
}

# Traduction du gabarit de la page d'accueil (template-v3.html). Ordre important : les phrases longues d'abord.
TPL_EN = [
    # <head>
    ("Veille IT Maroc : l'essentiel IT et cyber du Maroc, au quotidien", "Veille IT Maroc: Morocco's IT and cyber essentials, every day"),
    ("Alertes de sécurité, IA, cloud et marché IT : l'édition du __DATE__, résumée en français.",
     "Security alerts, AI, cloud and the IT market: the edition of __DATE__, summarised in English."),
    ('content="fr_MA"', 'content="en_GB"'),
    ('"inLanguage":"fr-MA"', '"inLanguage":"en"'),
    ("L'essentiel IT et cyber du Maroc, au quotidien.", "Morocco's IT and cyber essentials, every day."),
    # nav
    ("</b> · N° __EDN__", "</b> · No. __EDN__"),
    ('aria-label="Veille IT Maroc, accueil"', 'aria-label="Veille IT Maroc, home"'),
    ('<a href="a-propos.html">À propos</a>', '<a href="a-propos.html">About</a>'),
    ("Articles lus aujourd'hui sur cet appareil", "Articles read today on this device"),
    ('<span id="progt">0 lu</span>', '<span id="progt">0 read</span>'),
    # masthead, sections
    ("Actualité mise à jour en continu ·", "Updated throughout the day ·"),
    ('aria-label="À la une"', 'aria-label="Top story"'),
    ("<h2>À suivre</h2>", "<h2>Up next</h2>"),
    ("<h2>L'essentiel en 5 points</h2>", "<h2>5 things to know</h2>"),
    ("Ce qu'il faut retenir, et pourquoi · lecture 3 min", "What to remember, and why · 3 min read"),
    ("L'identité de Veille IT Maroc", "At the heart of Veille IT Maroc"),
    ("<h2>Maroc numérique</h2>", "<h2>Digital Morocco</h2>"),
    ("Décisions de la DGSSI, télécoms et opérateurs, datacenters, investissements IT et transformation numérique nationale.",
     "DGSSI decisions, telecoms and operators, data centres, IT investment and Morocco's digital transformation."),
    ("Newsletter gratuite", "Free newsletter"),
    ("Recevez « Le brief du matin » à 8 h", "Get the morning brief at 8 am"),
    ("Les actus IT et cyber du Maroc qui comptent, chaque matin dans votre boîte, en 5 minutes.",
     "The Moroccan IT and cyber news that matters, in your inbox every morning, in 5 minutes (newsletter in French)."),
    ('placeholder="votre@email.ma"', 'placeholder="you@email.ma"'),
    ('aria-label="Adresse e-mail"', 'aria-label="Email address"'),
    ("Je m'abonne", "Subscribe"),
    ("Gratuit, sans spam, désinscription en un clic.", "Free, no spam, one-click unsubscribe."),
    ('placeholder="Rechercher (ex. CVE, Fortinet, DGSSI)" aria-label="Rechercher"',
     'placeholder="Search (e.g. CVE, Fortinet, DGSSI)" aria-label="Search"'),
    ("Masquer les lus", "Hide read"),
    # footer
    ("L'essentiel IT &amp; cyber du Maroc, mis à jour en continu.", "Morocco's IT &amp; cyber essentials, updated throughout the day."),
    ('<a href="alertes/">Alertes de sécurité</a>', '<a href="alertes/">Security alerts</a>'),
    ("Éditions précédentes", "Past editions"),
    ("Contact et suggestions", "Contact and suggestions"),
    ("<h3>Méthode</h3>", "<h3>Method</h3>"),
    ("Les titres et résumés sont rédigés en français par Veille IT Maroc à partir des flux des sites ; l'article d'origine fait foi. Vos articles lus sont mémorisés sur cet appareil uniquement.",
     "Headlines and summaries are written by Veille IT Maroc from the sites' feeds, in French and English; the original article is the reference. Articles you have read are remembered on this device only."),
    # reader
    ('aria-label="Lecture de l\'article"', 'aria-label="Article reader"'),
    ('aria-label="Article précédent"', 'aria-label="Previous article"'),
    ('aria-label="Article suivant"', 'aria-label="Next article"'),
    ('aria-label="Fermer">Fermer<', 'aria-label="Close">Close<'),
    # script
    ('["maroc","Maroc"],["cyber","Cybersécurité"],["ia","IA et données"],["cloud","Cloud et infrastructure"],["biz","Business et marché"],["tech","Produits et tech"]',
     '["maroc","Morocco"],["cyber","Cybersecurity"],["ia","AI and data"],["cloud","Cloud and infrastructure"],["biz","Business and market"],["tech","Products and tech"]'),
    ('"il y a moins d\'une heure"', '"less than an hour ago"'),
    ("'il y a ' + h + ' h'", "h + ' h ago'"),
    ("j === 1 ? 'hier' : 'il y a ' + j + ' jours'", "j === 1 ? 'yesterday' : j + ' days ago'"),
    ('<span class="new">Nouveau</span>', '<span class="new">New</span>'),
    ("Photo : ${esc(i.ic || i.s)}", "Photo: ${esc(i.ic || i.s)}"),
    ("c.textContent = 'Photo : ' + im.dataset.c", "c.textContent = 'Photo: ' + im.dataset.c"),
    ("<h2>Dernières actualités</h2><p>Les derniers articles de chaque rubrique</p>", "<h2>Latest news</h2><p>The latest stories in each section</p>"),
    (">Toute la rubrique →</a>", ">Whole section →</a>"),
    ("<dt>Pourquoi c'est important</dt>", "<dt>Why it matters</dt>"),
    ("<dt>Qui est concerné</dt>", "<dt>Who is affected</dt>"),
    ("<dt>Action recommandée</dt>", "<dt>Recommended action</dt>"),
    ("Également important aujourd'hui", "Also important today"),
    ("Les autres actus qui comptent pour un RSI, avec leur analyse", "The other stories that matter to IT managers, with our analysis"),
    ("' articles de ' + sources.length + ' sources · ' + D.alerts.length + ' alertes CERT-FR · lecture de l\\'essentiel : 5 min.'",
     "' articles from ' + sources.length + ' sources · ' + D.alerts.length + ' CERT-FR alerts · key points in 5 min.'"),
    ("'Ce qu\\'il faut retenir de l\\'édition du ' + DATE + ', et pourquoi · lecture 3 min'",
     "'What to remember from the edition of ' + DATE + ', and why · 3 min read'"),
    ("' articles · édition du ' + DATE", "' articles · edition of ' + DATE"),
    ("' articles de ' + nsrc(inCat(PCAT)) + ' sources · édition du ' + DATE", "' articles from ' + nsrc(inCat(PCAT)) + ' sources · edition of ' + DATE"),
    ("(n > 1 ? ' nouvelles actus' : ' nouvelle actu') + ' depuis votre dernière visite'",
     "(n > 1 ? ' new stories' : ' new story') + ' since your last visit'"),
    ("À la une · ${esc(LBL[lead.c])}", "Top story · ${esc(LBL[lead.c])}"),
    ("[['dgssi', 'DGSSI et cyber nationale'], ['telecom', 'Télécoms et opérateurs'], ['dc', 'Datacenters et cloud'], ['invest', 'Investissements IT'], ['transfo', 'Transformation numérique']]",
     "[['dgssi', 'DGSSI and national cyber'], ['telecom', 'Telecoms and operators'], ['dc', 'Data centres and cloud'], ['invest', 'IT investment'], ['transfo', 'Digital transformation']]"),
    ("MTL[i.mt] || 'Maroc'", "MTL[i.mt] || 'Morocco'"),
    ("Pas d\\'actualité marocaine dans cette édition.", "No Moroccan news in this edition."),
    ("'Bientôt disponible'", "'Coming soon'"),
    ("'Lancement prochainement : l\\'inscription ouvrira ici.'", "'Launching soon: sign-up will open here.'"),
    ("Toutes les sources", "All sources"),
    ("` · ${up} plus haut`", "` · ${up} above`"),
    ("Voir les ${g.length - shown.length} autres · ${l}", "See ${g.length - shown.length} more · ${l}"),
    ("Aucun article ne correspond à ces filtres.", "No article matches these filters."),
    ("'Tout'", "'All'"),
    ("' lu' + (n > 1 ? 's' : '')", "' read'"),
    ("Titre original : ${esc(i.to)}", "Original title: ${esc(i.to)}"),
    ("Ce qui s\\'est passé", "What happened"),
    ("Lire l'article complet sur ${esc(i.s)} ↗", "Read the full article on ${esc(i.s)} ↗"),
    ("Partager sur LinkedIn", "Share on LinkedIn"),
    (">Copier le lien</button>", ">Copy link</button>"),
    ("<h4>À lire aussi</h4>", "<h4>Related</h4>"),
    ("Titre et résumé rédigés par Veille IT Maroc. L'article d'origine fait foi.",
     "Headline and summary written by Veille IT Maroc. The original article is the reference."),
    ("'Lien copié'", "'Link copied'"),
]


def translate_template(html_fr, lang="en"):
    """Applique TPL_EN (ou, en arabe, TPL_AR_PRE puis TPL_AR_MAP) au gabarit français ; renvoie (html, paires introuvables)."""
    out, missing = html_fr, []
    pairs = TPL_EN
    if lang == "ar":
        for fr, ar in TPL_AR_PRE:
            if fr not in out:
                missing.append(fr)
            out = out.replace(fr, ar, 1)
        pairs = [(fr, TPL_AR_MAP[fr]) for fr, _en in TPL_EN if TPL_AR_MAP.get(fr) is not None]
    for fr, en in pairs:
        if fr not in out:
            missing.append(fr)
        out = out.replace(fr, en)
    return out, missing


NEXT["ar"] = NEXT_AR
S["ar"] = S_AR
