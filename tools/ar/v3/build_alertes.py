#!/usr/bin/env python3
"""Page « Alertes de sécurité » de Veille IT Maroc (site/alertes/).

Appelé par build_v3.py (fonction run). Rassemble uniquement des alertes de sécurité importantes :
- data.json "alerts" : alertes CERT-FR (ANSSI) ;
- data.json "sec"    : alertes relevées par la tâche planifiée (maCERT/DGSSI, CERT-FR avis critiques,
                       éditeurs, Centre canadien pour la cybersécurité, traductions françaises du KEV) ;
- catalogue KEV de la CISA (failles exploitées), lu automatiquement sur le miroir GitHub officiel ;
- score CVSS et état d'exploitation (SSVC CISA) lus dans la base CVE officielle (CVEProject/cvelistV5).
L'historique est conservé dans site/alertes/alertes.json (45 jours) : rien n'est perdu d'une édition à l'autre.
Version anglaise (site/en/alertes/) : champs *_en des alertes (t_en, r_en, prod_en, ext_en, fixt_en, mit_en, st_en) ;
pour les failles KEV, le nom et la description d'origine de la CISA (en anglais) sont utilisés directement.

Usage autonome (pour la tâche planifiée) :
  python3 -I build_alertes.py --todo <dossier site>
  -> affiche en JSON les failles KEV des 30 derniers jours qui n'ont pas encore de titre français.
"""
import json, os, re, sys, html, urllib.request, concurrent.futures
from datetime import datetime, date, timedelta, timezone

KEV_URL = "https://raw.githubusercontent.com/cisagov/kev-data/develop/known_exploited_vulnerabilities.json"
CVE_URL = "https://raw.githubusercontent.com/CVEProject/cvelistV5/main/cves/{y}/{g}xxx/{c}.json"
KEEP_DAYS, KEV_DAYS, MAX_CVE_FETCH = 45, 30, 120
E = lambda s: html.escape(str(s or ""), quote=True)
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
LOC_FIELDS = ("t", "r", "prod", "ext", "fixt", "mit", "st")
MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "ماي", "يونيو", "يوليوز", "غشت", "شتنبر", "أكتوبر", "نونبر", "دجنبر"]
KEV_MIT_AR = "طبّقوا تصحيح الناشر أو إجراءاته دون تأخير؛ وإلا فافصلوا المنتج عن الإنترنت أو توقّفوا عن استخدامه."
SRC_AR = {"CERT-FR (avis)": "CERT-FR (نشرات)", "Centre canadien pour la cybersécurité": "المركز الكندي للأمن السيبراني"}
# Types de failles (CWE) en arabe, pour les titres automatiques des failles KEV
CWE_AR = {
    "CWE-20": "التحقق غير السليم من المدخلات", "CWE-22": "اجتياز المسارات", "CWE-24": "اجتياز المسارات",
    "CWE-77": "حقن الأوامر", "CWE-78": "حقن أوامر النظام", "CWE-79": "ثغرة XSS",
    "CWE-89": "حقن SQL", "CWE-91": "حقن XML", "CWE-94": "حقن الشيفرة", "CWE-116": "ترميز غير سليم للمخرجات",
    "CWE-119": "إفساد الذاكرة", "CWE-120": "تجاوز سعة المخزن المؤقت", "CWE-122": "تجاوز سعة الكومة",
    "CWE-200": "كشف المعلومات", "CWE-209": "كشف المعلومات", "CWE-269": "تدبير غير سليم للصلاحيات",
    "CWE-281": "تجاوز الأذونات", "CWE-284": "تحكم غير سليم في الوصول", "CWE-285": "ترخيص غير سليم",
    "CWE-287": "تجاوز المصادقة", "CWE-288": "تجاوز المصادقة", "CWE-290": "انتحال المصادقة",
    "CWE-305": "تجاوز المصادقة", "CWE-306": "غياب المصادقة", "CWE-338": "مولّد أرقام عشوائية ضعيف",
    "CWE-352": "ثغرة CSRF", "CWE-356": "انتحال (spoofing)", "CWE-416": "استخدام بعد التحرير (إفساد الذاكرة)",
    "CWE-420": "قناة بديلة غير محمية", "CWE-434": "رفع ملفات خطيرة", "CWE-470": "انعكاس غير آمن",
    "CWE-502": "إلغاء تسلسل غير آمن", "CWE-611": "ثغرة XXE", "CWE-636": "تجاوز المصادقة",
    "CWE-642": "الاستيلاء على الحسابات", "CWE-669": "تجاوز آليات التحكم", "CWE-732": "أذونات غير سليمة",
    "CWE-754": "السيطرة عبر برنامج التثبيت", "CWE-787": "كتابة خارج الحدود (إفساد الذاكرة)",
    "CWE-798": "بيانات اعتماد مضمّنة في الشيفرة", "CWE-843": "خلط الأنواع", "CWE-862": "غياب الترخيص",
    "CWE-863": "ترخيص غير سليم", "CWE-918": "ثغرة SSRF", "CWE-943": "حقن في الاستعلام",
    "CWE-1390": "مصادقة ضعيفة", "CWE-394": "تجاوز المصادقة", "CWE-140": "حقن الأوامر",
}
KEV_MIT_EN = "Apply the vendor's patch or mitigations without delay; otherwise take the product off the Internet or stop using it."

# Priorité des sources pour la carte principale d'un groupe (la plus petite gagne).
PRIO = {"maCERT (DGSSI)": 0, "CERT-FR": 1, "CERT-FR (avis)": 2, "Centre canadien pour la cybersécurité": 4, "CISA KEV": 9,
        "CERT-FR (advisories)": 2, "Canadian Centre for Cyber Security": 4}
SRC_EN = {"CERT-FR (avis)": "CERT-FR (advisories)", "Centre canadien pour la cybersécurité": "Canadian Centre for Cyber Security"}
SRC_HOME = {
    "CERT-FR": "https://cert.cyber.gouv.fr/alerte/", "CERT-FR (avis)": "https://cert.cyber.gouv.fr/avis/",
    "maCERT (DGSSI)": "https://www.dgssi.gov.ma/", "CISA KEV": "https://www.cisa.gov/known-exploited-vulnerabilities-catalog",
    "Centre canadien pour la cybersécurité": "https://www.cyber.gc.ca/fr/alertes-avis",
}

CWE_FR = {
    "CWE-20": "validation d'entrée incorrecte", "CWE-22": "traversée de répertoires", "CWE-24": "traversée de répertoires",
    "CWE-77": "injection de commandes", "CWE-78": "injection de commandes système", "CWE-79": "faille XSS",
    "CWE-89": "injection SQL", "CWE-91": "injection XML", "CWE-94": "injection de code", "CWE-116": "échappement de sortie incorrect",
    "CWE-119": "corruption de mémoire", "CWE-120": "dépassement de tampon", "CWE-122": "dépassement de tas",
    "CWE-200": "divulgation d'informations", "CWE-209": "divulgation d'informations", "CWE-269": "gestion des privilèges incorrecte",
    "CWE-281": "contournement des permissions", "CWE-284": "contrôle d'accès incorrect", "CWE-285": "autorisation incorrecte",
    "CWE-287": "contournement d'authentification", "CWE-288": "contournement d'authentification", "CWE-290": "usurpation d'authentification",
    "CWE-305": "contournement d'authentification", "CWE-306": "absence d'authentification", "CWE-338": "générateur aléatoire faible",
    "CWE-352": "faille CSRF", "CWE-356": "usurpation (spoofing)", "CWE-416": "use-after-free (corruption mémoire)",
    "CWE-420": "canal alternatif non protégé", "CWE-434": "téléversement de fichier dangereux", "CWE-470": "réflexion non sûre",
    "CWE-502": "désérialisation non sûre", "CWE-611": "faille XXE", "CWE-636": "contournement d'authentification",
    "CWE-642": "usurpation de comptes", "CWE-669": "contournement de contrôle", "CWE-732": "permissions incorrectes",
    "CWE-754": "prise de contrôle via l'installeur", "CWE-787": "écriture hors limites (corruption mémoire)",
    "CWE-798": "identifiants codés en dur", "CWE-843": "confusion de type", "CWE-862": "autorisation manquante",
    "CWE-863": "autorisation incorrecte", "CWE-918": "faille SSRF", "CWE-943": "injection dans une requête",
    "CWE-1390": "authentification faible", "CWE-394": "contournement d'authentification", "CWE-140": "injection de commandes",
}


def _get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "veille-it-maroc-build/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_kev():
    try:
        return _get(KEV_URL, 40).get("vulnerabilities", [])
    except Exception as e:
        print(f"[alertes] KEV indisponible ({e}) : historique conservé", file=sys.stderr)
        return None


def cvss_num(s):
    m = re.search(r"(\d+)[.,](\d)", str(s or ""))
    return float(f"{m.group(1)}.{m.group(2)}") if m else None


def fetch_cve(c):
    """Score CVSS (CNA puis ADP) et exploitation SSVC (CISA) depuis la base CVE officielle."""
    m = re.match(r"CVE-(\d{4})-(\d+)$", c)
    if not m: return None
    y, n = m.group(1), int(m.group(2))
    try:
        j = _get(CVE_URL.format(y=y, g=n // 1000, c=c), 10)
    except Exception:
        return None
    best, ex = None, ""
    cont = j.get("containers", {})
    for blk in [cont.get("cna", {})] + cont.get("adp", []):
        for mt in blk.get("metrics", []) or []:
            for key, lab in (("cvssV4_0", "4.0"), ("cvssV3_1", "3.1"), ("cvssV3_0", "3.0")):
                v = mt.get(key)
                if v and v.get("baseScore") is not None and best is None:
                    best = f"{str(v['baseScore']).replace('.', ',')} (CVSS {lab})"
            o = (mt.get("other") or {})
            if o.get("type") == "ssvc":
                for opt in o.get("content", {}).get("options", []):
                    if "Exploitation" in opt:
                        ex = {"active": "active", "poc": "poc"}.get(str(opt["Exploitation"]).lower(), "")
    return {"cvss": best or "", "ssvc": ex}


def kev_entry(v):
    vendor, prod = v.get("vendorProject", ""), v.get("product", "")
    pdisp = prod if prod.lower().startswith(vendor.lower()) else f"{vendor} {prod}".strip()
    cwe = next((CWE_FR[c] for c in v.get("cwes", []) if c in CWE_FR), "vulnérabilité")
    urls = re.findall(r"https?://[^\s;]+", v.get("notes", ""))
    pu = next((u for u in urls if "cisa.gov" not in u and "nvd.nist.gov" not in u), "")
    return {
        "id": "KEV:" + v["cveID"], "src": "CISA KEV", "cve": [v["cveID"]],
        "u": "https://www.cisa.gov/known-exploited-vulnerabilities-catalog?field_cve=" + v["cveID"],
        "t": f"{pdisp} : {cwe} exploitée", "auto": True, "en": v.get("shortDescription", ""),
        "vname": v.get("vulnerabilityName", ""), "d": v.get("dateAdded", ""), "prod": pdisp,
        "vendor": vendor, "product": prod, "cwes": v.get("cwes", []),
        "ex": "active", "ext": f"Exploitation active confirmée par la CISA (ajout au catalogue KEV le {fr_date(v.get('dateAdded'))}).",
        "kev": v.get("dateAdded", ""), "due": v.get("dueDate", ""),
        "rw": v.get("knownRansomwareCampaignUse") == "Known",
        "mit": "Appliquer le correctif ou les mesures de l'éditeur sans attendre ; à défaut, retirer le produit d'Internet ou cesser de l'utiliser.",
        "pu": pu,
    }


def fr_date(s, lang="fr"):
    try:
        d = date.fromisoformat(str(s)[:10]); mo = {"fr": MOIS, "ar": MONTHS_AR}.get(lang, MONTHS_EN)
        return f"{d.day} {mo[d.month - 1]} {d.year}"
    except Exception:
        return ""


def loc_entry(e, lang):
    """Entrée dans la langue voulue (anglais : champs *_en, sinon texte d'origine CISA pour le KEV, sinon français)."""
    if lang == "fr": return e
    if lang == "ar": return loc_entry_ar(e)
    o = dict(e)
    o["src"] = SRC_EN.get(e.get("src"), e.get("src"))
    if e.get("cvss"): o["cvss"] = str(e["cvss"]).replace(",", ".")
    for k in LOC_FIELDS:
        if e.get(k + "_en"): o[k] = e[k + "_en"]
    if e.get("src") == "CISA KEV":
        if not e.get("t_en") and e.get("vname"): o["t"] = e["vname"]
        if not e.get("r_en") and e.get("en"): o["r"] = e["en"]
        if not e.get("ext_en") and e.get("kev"):
            o["ext"] = f"Active exploitation confirmed by CISA (added to the KEV catalog on {fr_date(e['kev'], 'en')})."
        if not e.get("mit_en") and (e.get("auto") or not e.get("mit") or e.get("mit", "").startswith("Appliquer le correctif ou les mesures")):
            o["mit"] = KEV_MIT_EN
        o["auto"] = False   # le texte affiché est déjà l'original anglais
    return o


def loc_entry_ar(e):
    """Entrée en arabe : champs *_ar ; pour les failles KEV sans traduction, titre et textes arabes automatiques
    (type de faille CWE, date d'ajout), la description d'origine de la CISA restant visible en anglais."""
    o = dict(e)
    o["src"] = SRC_AR.get(e.get("src"), e.get("src"))
    for k in LOC_FIELDS:
        if e.get(k + "_ar"): o[k] = e[k + "_ar"]
    if e.get("src") == "CISA KEV":
        pdisp = e.get("prod") or " ".join(x for x in (e.get("vendor"), e.get("product")) if x)
        if not e.get("t_ar"):
            cwe = next((CWE_AR[c] for c in e.get("cwes", []) if c in CWE_AR), None)
            if not cwe:   # anciennes entrées sans liste CWE : retrouver le type depuis le titre français
                fr_t = e.get("t", "")
                cwe = next((CWE_AR[c] for c, v in CWE_FR.items() if v in fr_t and c in CWE_AR), None)
            o["t"] = f"{pdisp}: ثغرة {cwe} مستغلّة" if cwe else f"{pdisp}: ثغرة مستغلّة"
        if not e.get("r_ar"):
            o["r"] = f"أدرجت CISA هذه الثغرة في كتالوجها للثغرات المستغلّة فعلياً (KEV) يوم {fr_date(e.get('kev') or e.get('d'), 'ar')}." if (e.get("kev") or e.get("d")) else ""
        if not e.get("ext_ar") and e.get("kev"):
            o["ext"] = f"استغلال فعلي أكّدته CISA (أُضيفت إلى كتالوج KEV يوم {fr_date(e['kev'], 'ar')})."
        if not e.get("mit_ar") and (e.get("auto") or not e.get("mit") or e.get("mit", "").startswith("Appliquer le correctif ou les mesures")):
            o["mit"] = KEV_MIT_AR
        if not e.get("prod_ar"): o["prod"] = pdisp
    return o


A = {
    "fr": {"kev_group": "{p} : {n} vulnérabilités exploitées", "vendor": "Éditeur",
           "fix_oui": "Correctif disponible", "fix_partiel": "Correctif partiel", "fix_non": "Pas de correctif",
           "ex_active": "Exploitée activement", "ex_tentatives": "Tentatives d'exploitation", "ex_poc": "Preuve de concept publique",
           "maroc": "Maroc · maCERT", "kev": "Catalogue KEV CISA", "rw": "Utilisée par des rançongiciels",
           "nocvss": "CVSS non publié", "others": " et {n} autres",
           "due": "{d}{late} · délai imposé par la CISA aux agences fédérales américaines, bon repère de priorité", "late": " (dépassée)",
           "products": "Produits", "exploit": "Exploitation", "fix": "Correctif", "todo": "À faire", "due_k": "Échéance KEV",
           "sources": "Sources", "state": "État", "subs": "Détail des {n} éléments regroupés",
           "cisa_en": "Description de la CISA (en anglais)", "read": "Lire l'alerte ({s}) ↗", "vendor_fix": "Avis et correctif de l'éditeur ↗",
           "crit": "Critique", "high": "Élevée",
           "crumb": "Accueil", "crumb2": "Alertes", "h1": "Alertes de sécurité",
           "sub": "Uniquement les alertes qui demandent une action : failles exploitées, vulnérabilités critiques et avis officiels (CERT-FR, maCERT, CISA, éditeurs). Pas d'actualité. Mise à jour à chaque édition, historique de {k} jours.",
           "live": "Veille cybersécurité · mise à jour à chaque édition", "k_ex": "exploitées activement", "k_crit": "alertes critiques", "k_nofix": "sans correctif à ce jour", "k_kev": "failles ajoutées au catalogue KEV en 7 jours",
           "f_all": "Toutes", "f_new": "Nouvelles (48 h)", "f_ex": "Exploitées", "f_nofix": "Sans correctif", "f_ma": "Maroc",
           "src_aria": "Source", "all_src": "Toutes les sources",
           "ph": "Produit, éditeur ou CVE (ex. Fortinet, Exchange, CVE-2026-…)", "search": "Rechercher",
           "followed": "Sources suivies",
           "srcs": [("https://cert.cyber.gouv.fr/alerte/", "CERT-FR (ANSSI)", "alertes et avis critiques"),
                    ("https://www.dgssi.gov.ma/", "maCERT (DGSSI)", "bulletins de sécurité pour le Maroc"),
                    ("https://www.cisa.gov/known-exploited-vulnerabilities-catalog", "CISA KEV", "catalogue officiel des failles exploitées"),
                    ("https://www.cve.org/", "CVE.org", "scores CVSS et état d'exploitation"),
                    ("https://www.cyber.gc.ca/fr/alertes-avis", "Centre canadien pour la cybersécurité", "alertes en français")],
           "vendors": "Éditeurs : Microsoft, Cisco, Fortinet, Palo Alto Networks, Ivanti, VMware (Broadcom), Citrix, SAP, Oracle, Google Chrome, Apple…",
           "note": "Chaque alerte renvoie vers sa source officielle, qui fait foi. Données ouvertes : <a href=\"{j}\">alertes.json</a> · <a href=\"feed.xml\">flux RSS</a>.",
           "title": "Alertes de sécurité | Veille IT Maroc",
           "desc": "Les alertes de sécurité importantes pour les équipes IT au Maroc : failles exploitées, CVE critiques, CERT-FR, maCERT, CISA KEV.",
           "rss_t": "Alertes de sécurité", "rss_title": "Veille IT Maroc · Alertes de sécurité",
           "rss_desc": "Failles exploitées et vulnérabilités critiques, en français.", "rss_crit": "[Critique] ",
           "js_one": "alerte affichée", "js_many": "alertes affichées", "empty": "Aucune alerte ne correspond à ces filtres.", "reset": "Afficher toutes les alertes"},
    "en": {"kev_group": "{p}: {n} exploited vulnerabilities", "vendor": "Vendor",
           "fix_oui": "Patch available", "fix_partiel": "Partial patch", "fix_non": "No patch",
           "ex_active": "Actively exploited", "ex_tentatives": "Exploitation attempts", "ex_poc": "Public proof of concept",
           "maroc": "Morocco · maCERT", "kev": "CISA KEV catalog", "rw": "Used by ransomware",
           "nocvss": "CVSS not published", "others": " and {n} more",
           "due": "{d}{late} · deadline set by CISA for US federal agencies, a good priority marker", "late": " (passed)",
           "products": "Products", "exploit": "Exploitation", "fix": "Patch", "todo": "What to do", "due_k": "KEV deadline",
           "sources": "Sources", "state": "Status", "subs": "Details of the {n} grouped items",
           "cisa_en": "CISA description", "read": "Read the alert ({s}) ↗", "vendor_fix": "Vendor advisory and patch ↗",
           "crit": "Critical", "high": "High",
           "crumb": "Home", "crumb2": "Alerts", "h1": "Security alerts",
           "sub": "Only alerts that call for action: exploited flaws, critical vulnerabilities and official advisories (CERT-FR, maCERT, CISA, vendors). No news. Updated with every edition, {k}-day history.",
           "live": "Security watch · updated with every edition", "k_ex": "actively exploited", "k_crit": "critical alerts", "k_nofix": "with no patch yet", "k_kev": "flaws added to the KEV catalog in 7 days",
           "f_all": "All", "f_new": "New (48 h)", "f_ex": "Exploited", "f_nofix": "No patch", "f_ma": "Morocco",
           "src_aria": "Source", "all_src": "All sources",
           "ph": "Product, vendor or CVE (e.g. Fortinet, Exchange, CVE-2026-…)", "search": "Search",
           "followed": "Sources we follow",
           "srcs": [("https://cert.cyber.gouv.fr/alerte/", "CERT-FR (ANSSI)", "alerts and critical advisories (in French)"),
                    ("https://www.dgssi.gov.ma/", "maCERT (DGSSI)", "security bulletins for Morocco"),
                    ("https://www.cisa.gov/known-exploited-vulnerabilities-catalog", "CISA KEV", "official catalog of exploited vulnerabilities"),
                    ("https://www.cve.org/", "CVE.org", "CVSS scores and exploitation status"),
                    ("https://www.cyber.gc.ca/en/alerts-advisories", "Canadian Centre for Cyber Security", "alerts and advisories")],
           "vendors": "Vendors: Microsoft, Cisco, Fortinet, Palo Alto Networks, Ivanti, VMware (Broadcom), Citrix, SAP, Oracle, Google Chrome, Apple…",
           "note": "Each alert links to its official source, which is the reference. Open data: <a href=\"{j}\">alertes.json</a> · <a href=\"feed.xml\">RSS feed</a>.",
           "title": "Security alerts | Veille IT Maroc",
           "desc": "Security alerts that matter for IT teams in Morocco: exploited flaws, critical CVEs, CERT-FR, maCERT, CISA KEV.",
           "rss_t": "Security alerts", "rss_title": "Veille IT Maroc · Security alerts",
           "rss_desc": "Exploited flaws and critical vulnerabilities, in English.", "rss_crit": "[Critical] ",
           "js_one": "alert shown", "js_many": "alerts shown", "empty": "No alert matches these filters.", "reset": "Show all alerts"},
    "ar": {"kev_group": "{p}: {n} ثغرات مستغلّة", "vendor": "الناشر",
           "fix_oui": "التصحيح متوفر", "fix_partiel": "تصحيح جزئي", "fix_non": "لا يوجد تصحيح",
           "ex_active": "مستغلّة فعلياً", "ex_tentatives": "محاولات استغلال", "ex_poc": "إثبات مفهوم منشور",
           "maroc": "المغرب · maCERT", "kev": "كتالوج KEV لـ CISA", "rw": "تستعملها برامج الفدية",
           "nocvss": "CVSS غير منشور", "others": " و{n} أخرى",
           "due": "{d}{late} · أجل حدّدته CISA للوكالات الفيدرالية الأمريكية، وهو مؤشر جيد للأولوية", "late": " (انقضى)",
           "products": "المنتجات", "exploit": "الاستغلال", "fix": "التصحيح", "todo": "ما العمل", "due_k": "أجل KEV",
           "sources": "المصادر", "state": "الحالة", "subs": "تفاصيل العناصر المجمَّعة ({n})",
           "cisa_en": "وصف CISA (بالإنجليزية)", "read": "اقرأ التنبيه ({s}) ↗", "vendor_fix": "نشرة الناشر والتصحيح ↗",
           "crit": "حرجة", "high": "مرتفعة",
           "crumb": "الرئيسية", "crumb2": "التنبيهات", "h1": "التنبيهات الأمنية",
           "sub": "فقط التنبيهات التي تستدعي إجراءً: الثغرات المستغلّة، والثغرات الحرجة، والنشرات الرسمية (CERT-FR وmaCERT وCISA والناشرون). بلا أخبار عامة. تُحيَّن مع كل عدد، مع أرشيف {k} يوماً.",
           "live": "رصد الأمن السيبراني · يُحيَّن مع كل عدد", "k_ex": "مستغلّة فعلياً", "k_crit": "تنبيهات حرجة", "k_nofix": "بلا تصحيح إلى حدود الآن", "k_kev": "ثغرات أُضيفت إلى كتالوج KEV خلال 7 أيام",
           "f_all": "الكل", "f_new": "جديدة (48 ساعة)", "f_ex": "مستغلّة", "f_nofix": "بلا تصحيح", "f_ma": "المغرب",
           "src_aria": "المصدر", "all_src": "كل المصادر",
           "ph": "منتج أو ناشر أو CVE (مثلاً Fortinet أو Exchange أو CVE-2026-…)", "search": "بحث",
           "followed": "المصادر المتابَعة",
           "srcs": [("https://cert.cyber.gouv.fr/alerte/", "CERT-FR (ANSSI)", "تنبيهات ونشرات حرجة (بالفرنسية)"),
                    ("https://www.dgssi.gov.ma/", "maCERT (DGSSI)", "نشرات أمنية خاصة بالمغرب"),
                    ("https://www.cisa.gov/known-exploited-vulnerabilities-catalog", "CISA KEV", "الكتالوج الرسمي للثغرات المستغلّة"),
                    ("https://www.cve.org/", "CVE.org", "درجات CVSS وحالة الاستغلال"),
                    ("https://www.cyber.gc.ca/fr/alertes-avis", "المركز الكندي للأمن السيبراني", "تنبيهات ونشرات (بالفرنسية والإنجليزية)")],
           "vendors": "الناشرون: Microsoft وCisco وFortinet وPalo Alto Networks وIvanti وVMware (Broadcom) وCitrix وSAP وOracle وGoogle Chrome وApple…",
           "note": "يحيل كل تنبيه إلى مصدره الرسمي، الذي يبقى هو المرجع. بيانات مفتوحة: <a href=\"{j}\">alertes.json</a> · <a href=\"feed.xml\">خلاصة RSS</a>.",
           "title": "التنبيهات الأمنية | Veille IT Maroc",
           "desc": "التنبيهات الأمنية المهمة لفرق المعلوميات بالمغرب: الثغرات المستغلّة، وثغرات CVE الحرجة، وCERT-FR وmaCERT وCISA KEV.",
           "rss_t": "التنبيهات الأمنية", "rss_title": "Veille IT Maroc · التنبيهات الأمنية",
           "rss_desc": "الثغرات المستغلّة والثغرات الحرجة، بالعربية.", "rss_crit": "[حرجة] ",
           "js_one": "تنبيه معروض", "js_many": "تنبيهات معروضة", "empty": "لا يوجد أي تنبيه يطابق هذه المعايير.", "reset": "عرض كل التنبيهات"},
}


def entry_id(a, src):
    m = re.search(r"(CERTFR-\d{4}-(?:ALE|AVI)-\d+)", a.get("t", "") + " " + a.get("u", ""))
    if m: return m.group(1)
    if src == "CISA KEV" and a.get("cve"): return "KEV:" + a["cve"][0]
    return a.get("id") or (src + ":" + (a.get("u") or a.get("t", "")))


def load_history(out):
    p = os.path.join(out, "alertes", "alertes.json")
    try:
        h = json.load(open(p, encoding="utf-8"))
        return h.get("entries", []), h.get("cvecache", {})
    except Exception:
        return [], {}


def merge_entries(data, out, today, network=True):
    hist, cache = load_history(out)
    by = {e["id"]: e for e in hist}

    def put(e, override=True):
        old = by.get(e["id"])
        if old is None:
            by[e["id"]] = e
        elif override:
            keep_fr = old if not old.get("auto") and e.get("auto") else None
            merged = {**old, **{k: v for k, v in e.items() if v not in ("", None, [])}}
            if keep_fr:  # ne pas écraser une traduction française par le texte automatique
                for k in ("t", "r", "mit", "prod", "ext", "fixt"):
                    if keep_fr.get(k): merged[k] = keep_fr[k]
                merged["auto"] = False
            by[e["id"]] = merged

    kev = fetch_kev() if network else None
    if kev:
        lim = (today - timedelta(days=KEV_DAYS)).isoformat()
        for v in kev:
            if v.get("dateAdded", "") >= lim:
                put(kev_entry(v))
    for a in data.get("alerts", []):
        e = dict(a); e["src"] = "CERT-FR"; e["id"] = entry_id(a, "CERT-FR"); put(e)
    for a in data.get("sec", []):
        e = dict(a); e.setdefault("src", "CISA KEV" if a.get("kev") else "")
        e["id"] = entry_id(a, e["src"])
        if e["src"] == "CISA KEV":
            e["auto"] = False
            if e["id"] not in by:  # traduction d'une faille KEV pas encore relevée : attendre la donnée CISA
                by[e["id"]] = {**e, "ex": "active"}
                continue
        put(e)

    lim = (today - timedelta(days=KEEP_DAYS)).isoformat()
    entries = [e for e in by.values() if str(e.get("d", ""))[:10] >= lim or (e.get("ex") == "active" and e.get("fix") == "non")]

    # CVSS + exploitation depuis la base CVE officielle (avec cache)
    if network:
        need = []
        for e in entries:
            for c in e.get("cve", []):
                ce = cache.get(c)
                if ce is None or (not ce.get("cvss") and ce.get("at", "") < (today - timedelta(days=1)).isoformat()):
                    need.append(c)
        need = list(dict.fromkeys(need))[:MAX_CVE_FETCH]
        if need:
            with concurrent.futures.ThreadPoolExecutor(8) as ex:
                for c, r in zip(need, ex.map(fetch_cve, need)):
                    if r is not None:
                        cache[c] = {**r, "at": today.isoformat()}
    for e in entries:
        scores = [cvss_num(cache.get(c, {}).get("cvss")) or 0 for c in e.get("cve", [])]
        if not e.get("cvss") and scores and max(scores) > 0:
            c = e["cve"][scores.index(max(scores))]; e["cvss"] = cache[c]["cvss"]; e["cvss_src"] = "cve.org"
        if not e.get("ex") and any(cache.get(c, {}).get("ssvc") == "active" for c in e.get("cve", [])):
            e["ex"] = "active"; e.setdefault("ext", "Exploitation active signalée par la CISA (base CVE).")
        elif not e.get("ex") and any(cache.get(c, {}).get("ssvc") == "poc" for c in e.get("cve", [])):
            e["ex"] = "poc"
    used = {c for e in entries for c in e.get("cve", [])}
    cache = {k: v for k, v in cache.items() if k in used}
    return entries, cache


def group(entries, lang="fr"):
    """Regroupe les entrées qui parlent des mêmes CVE (ou de la même liste KEV du même jour)."""
    parent = list(range(len(entries)))
    def find(i):
        while parent[i] != i: parent[i] = parent[parent[i]]; i = parent[i]
        return i
    seen = {}
    for i, e in enumerate(entries):
        keys = list(e.get("cve", []))
        if e.get("src") == "CISA KEV" and e.get("vendor"):
            keys.append(f"kevgrp:{e['vendor']}|{e.get('product')}|{e.get('kev')}")
        for k in keys:
            if k in seen: parent[find(i)] = find(seen[k])
            else: seen[k] = i
    groups = {}
    for i, e in enumerate(entries): groups.setdefault(find(i), []).append(e)
    cards = []
    EXR = {"active": 0, "tentatives": 1, "poc": 2, "": 3}
    for g in groups.values():
        g.sort(key=lambda e: (PRIO.get(e.get("src"), 3), str(e.get("d", ""))))
        p = dict(g[0])
        cves = list(dict.fromkeys(c for e in g for c in e.get("cve", [])))
        srcs, seen_s = [], set()
        for e in g:
            s = e.get("src") or A[lang]["vendor"]
            if s in seen_s: continue
            seen_s.add(s); srcs.append((s, e.get("u", "")))
        kevs = [e for e in g if e.get("kev")]
        nums = [(cvss_num(e.get("cvss")) or 0, e.get("cvss")) for e in g if e.get("cvss")]
        first = lambda k: next((e[k] for e in g if e.get(k)), "")
        exv = min((e.get("ex", "") for e in g), key=lambda x: EXR.get(x, 3))
        kev_only = all(e.get("src") == "CISA KEV" for e in g)
        if kev_only and len(g) > 1:
            pdisp = g[0].get("prod") or g[0].get("vendor")
            p["t"] = A[lang]["kev_group"].format(p=pdisp, n=len(g))
            p["r"] = first("r") if all(e.get("r") == g[0].get("r") for e in g) else ""
        p.update({
            "cve": cves, "srcs": srcs, "kev": min((e["kev"] for e in kevs), default=""),
            "due": min((e["due"] for e in kevs if e.get("due")), default=""), "rw": any(e.get("rw") for e in g),
            "cvss": max(nums)[1] if nums else "", "ex": exv,
            "ext": p.get("ext") if p.get("ex") == exv and p.get("ext") else next((e.get("ext") for e in g if e.get("ex") == exv and e.get("ext")), ""),
            "prod": p.get("prod") or first("prod"), "mit": p.get("mit") if not p.get("auto") else (next((e["mit"] for e in g if e.get("mit") and not e.get("auto")), p.get("mit", ""))),
            "fix": p.get("fix") or first("fix"), "fixt": p.get("fixt") or first("fixt"), "pu": p.get("pu") or first("pu"),
            "d": max(str(e.get("d", ""))[:10] for e in g), "subs": g if len(g) > 1 else [],
            "auto": p.get("auto") and all(e.get("auto") for e in g),
            "maroc": any(e.get("src") == "maCERT (DGSSI)" or e.get("maroc") for e in g),
        })
        cs = cvss_num(p["cvss"]) or 0
        crit = exv == "active" or bool(p["kev"]) or cs >= 9 or p.get("sev") == "critique" or p.get("src") in ("CERT-FR", "maCERT (DGSSI)")
        high = cs >= 7 or exv in ("tentatives", "poc") or p.get("sev") == "haute"
        if not (crit or high): continue
        p["lvl"] = "critique" if crit else "haute"
        cards.append(p)
    cards.sort(key=lambda c: (c["d"], c["lvl"] == "critique", cvss_num(c.get("cvss")) or 0), reverse=True)
    return cards


CSS = """<style>
.page.wide{max-width:1180px}
.al-hero{margin:calc(-1*clamp(22px,3.4vw,48px)) calc(50% - 50vw) 0;padding:clamp(26px,3.6vw,50px) max(5vw,16px) clamp(26px,3vw,40px)}
.al-hero .in{max-width:1180px;margin:0 auto}
.al-hero .crumb,.al-hero .crumb a{color:#a3b0b8}
.al-hero .k{margin:10px 0 8px;font:500 12.5px "IBM Plex Mono",monospace;letter-spacing:.1em;text-transform:uppercase;color:#e8a317;display:flex;align-items:center;gap:8px}
.pulse{width:9px;height:9px;border-radius:50%;background:#d0110a;box-shadow:0 0 0 0 rgba(208,17,10,.7);animation:pl 1.8s infinite}
@keyframes pl{70%{box-shadow:0 0 0 10px rgba(208,17,10,0)}100%{box-shadow:0 0 0 0 rgba(208,17,10,0)}}
@media(prefers-reduced-motion:reduce){.pulse{animation:none}}
.al-hero h1{color:#fff;margin:0}.al-hero .sub{margin:10px 0 0;color:#c4ced4;max-width:820px}
.al-kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:24px 0 0}
.al-kpis div{position:relative;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);border-top:3px solid var(--kc,#e8a317);border-radius:6px;padding:14px 16px 14px 60px;min-height:74px}
.al-kpis svg{position:absolute;left:16px;top:18px;width:30px;height:30px;fill:var(--kc,#e8a317)}
.al-kpis b{display:block;font:600 34px/1 "Source Serif 4",serif;color:#fff}
.al-kpis span{font-size:13px;color:#c4ced4}
.al-kpis .kx{--kc:#ff4d3f}.al-kpis .kc{--kc:#e8a317}.al-kpis .kn{--kc:#f08a7e}.al-kpis .kk{--kc:#7fb8d4}
.al-ctl{position:sticky;top:58px;z-index:5;background:var(--panel);margin-top:22px;padding:10px 12px;display:flex;flex-wrap:wrap;gap:8px;align-items:center;border:1px solid var(--rule);border-radius:8px;box-shadow:0 6px 18px rgba(16,25,30,.08)}
.al-ctl button{border:1px solid var(--rule);background:var(--bg);color:var(--ink);border-radius:999px;padding:7px 13px;font-size:14px;font-weight:600;cursor:pointer;min-height:36px}
.al-ctl button:hover{border-color:var(--ink)}
.al-ctl button[aria-pressed=true]{background:var(--red);color:#fff;border-color:var(--red)}
.al-ctl input,.al-ctl select{border:1px solid var(--rule);background:var(--bg);color:var(--ink);border-radius:6px;padding:8px 10px;font:inherit;font-size:14px;min-height:36px}
.al-ctl input{flex:1 1 220px}
.al[hidden],.al-empty[hidden]{display:none!important}
.al-ctl button small{font-weight:500;opacity:.75}
.al-empty{margin:16px 0;padding:22px;border:1px dashed var(--rule);border-radius:6px;text-align:center;background:var(--panel)}
.al-empty p{margin:0 0 10px}
.al-empty button{border:0;background:var(--red);color:#fff;border-radius:4px;padding:9px 16px;font-weight:700;cursor:pointer}
.al-count{font:500 12.5px "IBM Plex Mono",monospace;letter-spacing:.05em;text-transform:uppercase;color:var(--mute);margin:16px 0 0}
.al-grid{list-style:none;margin:12px 0 0;padding:0;display:grid;gap:16px}
.al{position:relative;background:var(--panel);border:1px solid var(--rule);border-radius:8px;padding:18px 20px 18px 18px;display:grid;grid-template-columns:76px minmax(0,1fr) auto;gap:4px 18px;overflow:hidden;transition:box-shadow .2s}
.al:hover{box-shadow:0 10px 28px rgba(16,25,30,.12)}
.al::before{content:"";position:absolute;inset:0 auto 0 0;width:5px;background:#e07b00}
.al.critique::before{background:linear-gradient(180deg,#d0110a,#7a1d14)}
.al.critique{background:linear-gradient(90deg,rgba(208,17,10,.05),transparent 40%) var(--panel)}
.vt{grid-row:1/span 2;position:relative;width:76px;height:76px;border-radius:10px;background:var(--vt);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden;box-shadow:inset 0 -3px 0 rgba(0,0,0,.25)}
.vt svg{position:absolute;inset:0;width:100%;height:100%}
.vt b{position:relative;font:600 28px/1 "Source Serif 4",serif}
.vt span{position:relative;font:600 9.5px Inter,sans-serif;letter-spacing:.04em;text-transform:uppercase;opacity:.85;margin-top:5px;max-width:68px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.al .main{min-width:0}
.al .top{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font:500 12px "IBM Plex Mono",monospace;color:var(--mute);text-transform:uppercase;letter-spacing:.04em}
.al .lvl{font:700 11px Inter,sans-serif;letter-spacing:.06em;border-radius:3px;padding:3px 7px;color:#fff;background:#e07b00}
.al.critique .lvl{background:var(--red)}
.al h2{font-size:21px;line-height:1.25;margin:6px 0 4px}
.al h2 a{text-decoration:none}.al h2 a:hover{text-decoration:underline}
.al .r{margin:0 0 6px;color:var(--ink)}
.al .score{grid-row:1/span 2;grid-column:3;position:relative;width:84px;text-align:center}
.al .score svg{width:72px;height:72px;display:block;margin:0 auto}
.al .score .tr{fill:none;stroke:var(--rule);stroke-width:6}
.al .score b{position:absolute;top:20px;left:0;right:0;font:600 24px/1 "Source Serif 4",serif;color:var(--mute)}
.al .score span{display:block;font-size:10.5px;color:var(--mute);margin-top:2px;line-height:1.2}
.al .bd{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 8px}
.al .bd span{font:700 11px Inter,sans-serif;text-transform:uppercase;letter-spacing:.04em;border-radius:3px;padding:3px 7px}
.b-ex{background:var(--red);color:#fff}.b-kev{background:var(--ink);color:var(--bg)}.b-rw{background:#5b1a7a;color:#fff}
.b-poc{background:var(--saf);color:#10191e}.b-ok{background:#1f7a4d;color:#fff}.b-no{border:1px solid var(--red);color:var(--red)}
.b-part{border:1px solid #b07a0c;color:#8a5d00}.b-ma{background:#0b6e4f;color:#fff}
.al dl{grid-column:2/-1;display:grid;grid-template-columns:max-content minmax(0,1fr);gap:6px 14px;margin:8px 0 0;font-size:14.5px;background:var(--bg);border:1px solid var(--rule);border-radius:6px;padding:12px 14px}
.al dt{font:600 11.5px "IBM Plex Mono",monospace;letter-spacing:.04em;text-transform:uppercase;color:var(--mute);padding-top:2px}
.al dd{margin:0}
.al dd a{font-family:"IBM Plex Mono",monospace;font-size:13px}
.al .act{grid-column:2/-1;display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.al .act a{font-size:14px;font-weight:600;text-decoration:none;border:1px solid var(--rule);border-radius:4px;padding:8px 13px;background:var(--bg);color:var(--ink)}
.al .act a:hover{border-color:var(--ink)}
.al .act a.pri{background:var(--red);color:#fff;border-color:var(--red)}
.al details{grid-column:2/-1;font-size:14px;margin-top:8px}
.al details summary{cursor:pointer;color:var(--slate);font-weight:600}
.al details li{margin:4px 0}
.al-srcs{margin:44px calc(50% - 50vw) 0;padding:30px max(5vw,16px);font-size:15px}
.al-srcs>*{max-width:1180px;margin-left:auto;margin-right:auto}
.al-srcs h2{color:#fff;margin-top:0}
.al-srcs ul{list-style:none;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:10px}
.al-srcs li{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);border-left:3px solid #e8a317;border-radius:6px;padding:10px 12px;color:#c4ced4}
.al-srcs a{color:#fff;font-weight:600}.al-srcs .note{color:#a3b0b8}.al-srcs .note a{color:#e8a317}
@media(max-width:700px){.al-kpis{grid-template-columns:1fr 1fr;gap:8px}.al-kpis div{padding:10px 12px;min-height:0}.al-kpis svg{position:static;width:22px;height:22px;display:block;margin-bottom:6px}.al-kpis b{font-size:26px}.al-kpis span{font-size:12px;display:block;line-height:1.3}
.al{grid-template-columns:52px minmax(0,1fr);padding:14px 14px 14px 16px;gap:4px 12px}.vt{width:52px;height:52px;grid-row:auto;border-radius:8px}.vt b{font-size:20px}.vt span{display:none}
.al .score{grid-row:auto;grid-column:1/-1;width:auto;display:flex;align-items:center;gap:10px;text-align:left}.al .score svg{width:44px;height:44px;margin:0}.al .score b{position:static;font-size:20px}
.al dl,.al .act,.al details{grid-column:1/-1}.al dl{grid-template-columns:minmax(0,1fr)}.al dt{margin-top:6px}.al-ctl{position:static}}
</style>"""

JS = """<script>
(function(){
var list=document.getElementById('alg'),cards=[].slice.call(list.children),q=document.getElementById('alq'),s=document.getElementById('als'),cnt=document.getElementById('alc'),emp=document.getElementById('alempty'),f='all';
function norm(x){x=(x||'').toLowerCase();return x.normalize?x.normalize('NFD').replace(/[\u0300-\u036f]/g,''):x;}
cards.forEach(function(c){c._t=norm(c.dataset.txt);});
var btns=[].slice.call(document.querySelectorAll('[data-f]'));
btns.forEach(function(b){var k=b.dataset.f,n=k==='all'?cards.length:cards.filter(function(c){return c.dataset[k]==='1';}).length;b.insertAdjacentHTML('beforeend',' <small>('+n+')</small>');});
function setF(k){f=k;btns.forEach(function(x){x.setAttribute('aria-pressed',String(x.dataset.f===k));});}
function run(){var words=norm(q.value).split(" ").filter(Boolean),src=s.value,n=0;
cards.forEach(function(c){var ok=(f==='all'||c.dataset[f]==='1')&&(!src||c.dataset.src.split('|').indexOf(src)>=0)&&words.every(function(w){return c._t.indexOf(w)>=0;});c.hidden=!ok;c.style.display=ok?'':'none';if(ok)n++;});
cnt.textContent=n+' '+(n>1?'__MANY__':'__ONE__');emp.hidden=n>0;emp.style.display=n>0?'none':'';}
btns.forEach(function(b){b.addEventListener('click',function(){setF(b.dataset.f);run();});});
q.addEventListener('input',function(){if(q.value){setF('all');s.value='';}run();});
s.addEventListener('change',run);
document.getElementById('alreset').addEventListener('click',function(){q.value='';s.value='';setF('all');run();});
q.value='';s.value='';
var h=decodeURIComponent(location.hash.slice(1));if(/^CVE-/i.test(h)){q.value=h;}run();
})();
</script>"""

FIXB = {"oui": "b-ok", "partiel": "b-part", "non": "b-no"}
EXB = {"active": "b-ex", "tentatives": "b-ex", "poc": "b-poc"}


def fnv(s):
    h = 2166136261
    for ch in s.encode("utf-8"): h = ((h ^ ch) * 16777619) & 0xffffffff
    return h

VENDORS = [("fortios", "Fortinet"), ("forti", "Fortinet"), ("microsoft", "Microsoft"), ("exchange", "Microsoft"), ("windows", "Microsoft"),
           ("azure", "Microsoft"), ("office", "Microsoft"), ("cisco", "Cisco"), ("vmware", "VMware"), ("broadcom", "VMware"), ("google", "Google"),
           ("chrom", "Google"), ("android", "Google"), ("apple", "Apple"), ("ios", "Apple"), ("oracle", "Oracle"), ("java se", "Oracle"), ("sap ", "SAP"),
           ("ivanti", "Ivanti"), ("citrix", "Citrix"), ("netscaler", "Citrix"), ("palo alto", "Palo Alto"), ("pan-os", "Palo Alto"),
           ("juniper", "Juniper"), ("check point", "Check Point"), ("barracuda", "Barracuda"), ("sonicwall", "SonicWall"), ("ibm", "IBM"),
           ("apache", "Apache"), ("nginx", "NGINX"), ("openssh", "OpenSSH"), ("linux", "Linux"), ("drupal", "Drupal"), ("synology", "Synology"),
           ("atlassian", "Atlassian"), ("confluence", "Atlassian"), ("jira", "Atlassian"), ("adobe", "Adobe"), ("mozilla", "Mozilla"),
           ("firefox", "Mozilla"), ("wordpress", "WordPress"), ("gitlab", "GitLab"), ("github", "GitHub"), ("samsung", "Samsung"), ("dell", "Dell"),
           ("hpe", "HPE"), ("hewlett", "HPE"), ("zyxel", "Zyxel"), ("d-link", "D-Link"), ("tp-link", "TP-Link"), ("qnap", "QNAP"), ("veeam", "Veeam"),
           ("sophos", "Sophos"), ("trend micro", "Trend Micro"), ("f5 ", "F5"), ("big-ip", "F5"), ("mitel", "Mitel"), ("micollab", "Mitel"), ("typo3", "TYPO3")]
MONO = {"Microsoft": "MS", "VMware": "VM", "Fortinet": "FT", "Google": "G", "Oracle": "O", "Apple": "A", "Cisco": "C", "Apache": "A", "Linux": "L", "Drupal": "D", "Synology": "SY", "Barracuda": "BA", "Ivanti": "IV", "Citrix": "CX", "Juniper": "J", "Mitel": "MT", "NGINX": "N", "OpenSSH": "SSH", "IBM": "IBM", "SAP": "SAP", "HPE": "HPE", "F5": "F5", "TYPO3": "T3"}
TILE_BG = ["#10191e", "#2e6f8e", "#0f5b44", "#7a1d14", "#5b1a7a", "#8a5d00", "#1d3b4f", "#3c4a52"]


def vendor_of(c):
    t = " " + (c.get("prod") or c.get("t") or "").lower() + " "
    for k, v in VENDORS:
        if k in t: return v
    w = re.sub(r"[^\w\-. ]", " ", c.get("prod") or "").split()
    return w[0][:14] if w else "?"


def vendor_tile(c):
    v = vendor_of(c)
    parts = re.findall(r"[A-Za-z0-9]+", v)
    mono = MONO.get(v) or ((parts[0][:1] + parts[1][:1]) if len(parts) > 1 else (v[:2] if v[:2].isupper() else v[:1].upper() + v[1:2].lower()))
    bg = TILE_BG[fnv(v) % len(TILE_BG)] if v != "?" else "#3c4a52"
    return (f'<div class="vt" style="--vt:{bg}" aria-hidden="true"><svg viewBox="0 0 64 64"><g fill="#fff" fill-opacity=".08">'
            f'<rect x="14" y="14" width="36" height="36"/><rect x="14" y="14" width="36" height="36" transform="rotate(45 32 32)"/></g></svg>'
            f'<b>{E(mono)}</b><span>{E(v)}</span></div>')


def ring(cs, lvl, lang, sub, nocvss):
    if not cs:
        return f'<div class="score"><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="27" class="tr"/></svg><b>–</b><span>{E(nocvss)}</span></div>'
    col = "#d0110a" if cs >= 9 else ("#e07b00" if cs >= 7 else "#2e6f8e")
    L = 2 * 3.14159 * 27
    num = str(cs).replace(".", ",") if lang == "fr" else str(cs)
    return (f'<div class="score"><svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="27" class="tr"/>'
            f'<circle cx="32" cy="32" r="27" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" stroke-dasharray="{L*cs/10:.1f} {L:.1f}" transform="rotate(-90 32 32)"/></svg>'
            f'<b style="color:{col}">{E(num)}</b><span>{E(sub)}</span></div>')


def card_html(c, today, lang="fr"):
    T = A[lang]
    m = re.match(r"^(CERTFR-\S+)\s*-\s*(.*)$", c.get("t", ""))
    ref, title = (m.group(1), m.group(2)) if m else ("", c.get("t", ""))
    srcnames = [s for s, _ in c["srcs"]]
    bd = []
    if c.get("maroc"): bd.append(("b-ma", T["maroc"]))
    if c.get("ex") in EXB: bd.append((EXB[c["ex"]], T["ex_" + c["ex"]]))
    if c.get("kev"): bd.append(("b-kev", T["kev"]))
    if c.get("rw"): bd.append(("b-rw", T["rw"]))
    if c.get("fix") in FIXB: bd.append((FIXB[c["fix"]], T["fix_" + c["fix"]]))
    bdh = "".join(f'<span class="{k}">{E(l)}</span>' for k, l in bd)
    cs = cvss_num(c.get("cvss"))
    score = ring(cs, c["lvl"], lang, re.sub(r"^[^(]*", "", c.get("cvss") or "").strip("()") or "CVSS", T["nocvss"])
    cves = c.get("cve", [])
    cvh = ", ".join(f'<a href="https://www.cve.org/CVERecord?id={E(x)}" target="_blank" rel="noopener">{E(x)}</a>' for x in cves[:12])
    if len(cves) > 12: cvh += T["others"].format(n=len(cves) - 12)
    row = lambda k, v: f"<dt>{k}</dt><dd>{v}</dd>" if v else ""
    due = ""
    if c.get("due"):
        late = c["due"] < today.isoformat()
        due = T["due"].format(d=fr_date(c["due"], lang), late=T["late"] if late else "")
    srch = " · ".join(f'<a href="{E(u)}" target="_blank" rel="noopener">{E(s)}</a>' if u else E(s) for s, u in c["srcs"])
    dl = (row(T["products"], E(c.get("prod"))) + row("CVE", cvh) + row(T["exploit"], E(c.get("ext"))) +
          row(T["fix"], E(c.get("fixt"))) + row(T["todo"], E(c.get("mit"))) + row(T["due_k"], E(due)) +
          row(T["sources"], srch) + row(T["state"], E(c.get("st"))))
    subs = ""
    if c.get("subs"):
        lis = "".join(f'<li><b>{E(", ".join(e.get("cve", [])) or e.get("src"))}</b> · {E(e.get("src"))} : {E(e.get("t"))}</li>' for e in c["subs"])
        subs = f'<details><summary>{T["subs"].format(n=len(c["subs"]))}</summary><ul>{lis}</ul></details>'
    en = ""
    if c.get("auto") and c.get("en"):
        en = f'<details><summary>{T["cisa_en"]}</summary><p>{E(c["en"])}</p></details>'
    acts = f'<a class="pri" href="{E(c["u"])}" target="_blank" rel="noopener">{E(T["read"].format(s=c["srcs"][0][0]))}</a>'
    if c.get("pu") and c["pu"] != c["u"]: acts += f'<a href="{E(c["pu"])}" target="_blank" rel="noopener">{E(T["vendor_fix"])}</a>'
    txt = " ".join([title, ref, c.get("r", ""), c.get("prod", ""), " ".join(cves), " ".join(srcnames)]).lower()
    data = (f'data-src="{E("|".join(srcnames))}" data-txt="{E(txt)}" data-ex="{int(c.get("ex") == "active")}" '
            f'data-kev="{int(bool(c.get("kev")))}" data-c9="{int((cs or 0) >= 9)}" data-nofix="{int(c.get("fix") == "non")}" '
            f'data-ma="{int(bool(c.get("maroc")))}" data-new="{int(c["d"] >= (today - timedelta(days=2)).isoformat())}"')
    anchor = E(ref or (cves[0] if cves else c["id"]).replace(":", "-"))
    return (f'<li class="al {c["lvl"]}" id="{anchor}" {data}>{vendor_tile(c)}<div class="main"><div class="top"><span class="lvl">{T["crit"] if c["lvl"] == "critique" else T["high"]}</span>'
            f'<span>{E(fr_date(c["d"], lang))}</span>{"<span>· " + E(ref) + "</span>" if ref else ""}<span>· {E(srcnames[0])}</span></div>'
            f'<h2><a href="{E(c["u"])}" target="_blank" rel="noopener">{E(title)}</a></h2>'
            f'{"<p class=r>" + E(c.get("r")) + "</p>" if c.get("r") else ""}<div class="bd">{bdh}</div></div>{score}'
            f'<dl>{dl}</dl>{subs}{en}<div class="act">{acts}</div></li>')


def render(cards, entries, out_dir, shell, site, today, lang, json_href, url_path):
    """Écrit <out_dir>/alertes/index.html et feed.xml dans la langue voulue."""
    T = A[lang]
    os.makedirs(os.path.join(out_dir, "alertes"), exist_ok=True)
    wk = (today - timedelta(days=7)).isoformat()
    n_ex = sum(c.get("ex") == "active" for c in cards)
    n_nofix = sum(c.get("fix") == "non" for c in cards)
    n_kev7 = sum(1 for e in entries if e.get("kev", "") >= wk and e.get("src") == "CISA KEV")
    n_crit = sum(c["lvl"] == "critique" for c in cards)
    srcs = sorted({s for c in cards for s, _ in c["srcs"]}, key=lambda s: (PRIO.get(s, 3), s))
    opts = "".join(f'<option value="{E(s)}">{E(s)}</option>' for s in srcs)
    srcl = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{E(n)}</a> : {E(d)}</li>' if lang == "fr" else
                   f'<li><a href="{u}" target="_blank" rel="noopener">{E(n)}</a>: {E(d)}</li>' for u, n, d in T["srcs"])
    ico = lambda d: f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
    I_EX = "M12 2 1 21h22L12 2zm0 6 1 7h-2l1-7zm0 9.2a1.3 1.3 0 1 1 0 2.6 1.3 1.3 0 0 1 0-2.6z"
    I_CR = "M12 1 3 5v6c0 5.5 3.8 10.7 9 12 5.2-1.3 9-6.5 9-12V5l-9-4zm-1 6h2v6h-2V7zm0 8h2v2h-2v-2z"
    I_NF = "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm5 13.6L15.6 17 12 13.4 8.4 17 7 15.6 10.6 12 7 8.4 8.4 7 12 10.6 15.6 7 17 8.4 13.4 12 17 15.6z"
    I_KV = "M4 3h12l4 4v14H4V3zm3 6v2h10V9H7zm0 4v2h10v-2H7zm0 4v2h6v-2H7z"
    body = f"""<div class="al-hero brandband ph-alertes"><div class="in"><p class="crumb"><a href="../">{T['crumb']}</a> {'‹' if lang == 'ar' else '›'} {T['crumb2']}</p>
<p class="k"><span class="pulse"></span>{E(T['live'])}</p>
<h1>{T['h1']}</h1>
<p class="sub">{E(T['sub'].format(k=KEEP_DAYS))}</p>
<div class="al-kpis"><div class="kx">{ico(I_EX)}<b>{n_ex}</b><span>{T['k_ex']}</span></div><div class="kc">{ico(I_CR)}<b>{n_crit}</b><span>{T['k_crit']}</span></div>
<div class="kn">{ico(I_NF)}<b>{n_nofix}</b><span>{T['k_nofix']}</span></div><div class="kk">{ico(I_KV)}<b>{n_kev7}</b><span>{T['k_kev']}</span></div></div></div></div>
<div class="al-ctl" role="search">
<button data-f="all" aria-pressed="true">{T['f_all']}</button><button data-f="new" aria-pressed="false">{T['f_new']}</button><button data-f="ex" aria-pressed="false">{T['f_ex']}</button>
<button data-f="nofix" aria-pressed="false">{T['f_nofix']}</button><button data-f="c9" aria-pressed="false">CVSS ≥ 9</button><button data-f="ma" aria-pressed="false">{T['f_ma']}</button>
<select id="als" autocomplete="off" aria-label="{T['src_aria']}"><option value="">{T['all_src']}</option>{opts}</select>
<input id="alq" type="search" autocomplete="off" placeholder="{E(T['ph'])}" aria-label="{T['search']}">
</div>
<p class="al-count" id="alc"></p>
<div class="al-empty" id="alempty" hidden><p>{T['empty']}</p><button type="button" id="alreset">{T['reset']}</button></div>
<ol class="al-grid" id="alg">{"".join(card_html(c, today, lang) for c in cards)}</ol>
<section class="al-srcs brandband"><h2>{T['followed']}</h2><ul>
{srcl}
<li>{E(T['vendors'])}</li>
</ul><p class="note">{T['note'].format(j=json_href)}</p></section>"""
    page = shell(T["title"], T["desc"], "alertes/", body, 1,
                 extra_head=CSS + f'<link rel="alternate" type="application/rss+xml" title="{T["rss_t"]}" href="{site}/{url_path}alertes/feed.xml">')
    js = JS.replace("__ONE__", T["js_one"]).replace("__MANY__", T["js_many"])
    page = page.replace('<div class="page">', '<div class="page wide">', 1).replace("</body>", js + "\n</body>", 1)
    open(os.path.join(out_dir, "alertes", "index.html"), "w", encoding="utf-8").write(page)
    rss = "".join(
        f"<item><title>{E((T['rss_crit'] if c['lvl'] == 'critique' else '') + c['t'])}</title><link>{E(c['u'])}</link>"
        f"<guid isPermaLink=\"false\">{E(c['id'])}</guid><pubDate>{datetime.fromisoformat(c['d'] + 'T00:00:00+00:00').strftime('%a, %d %b %Y %H:%M:%S +0000') if re.match(r'^\d{4}-\d\d-\d\d$', c['d']) else ''}</pubDate>"
        f"<description>{E(c.get('r') or c.get('ext') or '')}</description></item>" for c in cards[:60])
    open(os.path.join(out_dir, "alertes", "feed.xml"), "w", encoding="utf-8").write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{T["rss_title"]}</title>'
        f"<link>{site}/{url_path}alertes/</link><description>{T['rss_desc']}</description><language>{lang}</language>{rss}</channel></rss>\n")
    return n_crit, n_ex


def run(data, out, shell, site, today, network=True, extra=None):
    """extra = {"en": (dossier de sortie anglais, shell anglais)} : écrit aussi la page en anglais."""
    os.makedirs(os.path.join(out, "alertes"), exist_ok=True)
    entries, cache = merge_entries(data, out, today, network)
    json.dump({"generated": data.get("generated"), "about": "Historique des alertes de sécurité de Veille IT Maroc (45 jours).",
               "entries": sorted(entries, key=lambda e: str(e.get("d", "")), reverse=True), "cvecache": cache},
              open(os.path.join(out, "alertes", "alertes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    cards = group(entries)
    n_crit, n_ex = render(cards, entries, out, shell, site, today, "fr", "alertes.json", "")
    for lang, (out_l, shell_l) in (extra or {}).items():
        try:
            render(group([loc_entry(e, lang) for e in entries], lang), entries, out_l, shell_l, site, today, lang,
                   "../../alertes/alertes.json", lang + "/")
        except Exception as exc:
            print(f"[alertes] ÉCHEC de la version {lang} : {exc!r}", file=sys.stderr)
    print(f"[alertes] {len(cards)} alertes affichées ({n_crit} critiques, {n_ex} exploitées) à partir de {len(entries)} entrées")
    return len(cards)


def todo(out, today):
    hist, _ = load_history(out)
    done = {e["id"] for e in hist if not e.get("auto")}
    kev = fetch_kev() or []
    lim = (today - timedelta(days=KEV_DAYS)).isoformat()
    res = [{"cve": v["cveID"], "dateAdded": v["dateAdded"], "vendor": v["vendorProject"], "product": v["product"],
            "name": v["vulnerabilityName"], "description": v["shortDescription"], "notes": v.get("notes", "")}
           for v in kev if v.get("dateAdded", "") >= lim and "KEV:" + v["cveID"] not in done]
    print(json.dumps(sorted(res, key=lambda x: x["dateAdded"], reverse=True), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--todo":
        todo(sys.argv[2], datetime.now(timezone.utc).date())
    else:
        print(__doc__)
