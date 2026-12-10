"""Textes arabes du site Veille IT Maroc (arabe standard moderne, usages marocains).

Importé par i18n.py. Mois à la marocaine (يناير … دجنبر), chiffres 0-9, lecture de droite à gauche.
Les noms propres, marques et sigles restent en caractères latins (Microsoft, CVE, DGSSI, maCERT…).
"""

MONTHS_AR = ["يناير", "فبراير", "مارس", "أبريل", "ماي", "يونيو", "يوليوز", "غشت", "شتنبر", "أكتوبر", "نونبر", "دجنبر"]
DAYS_AR = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]


def plural(n, one, two, few, many):
    """Accord du nom après un nombre : 1, 2, 3 à 10, 11 et plus."""
    if n == 1: return one
    if n == 2: return two
    if 3 <= n % 100 <= 10: return f"{n} {few}"
    return f"{n} {many}"


def n_art(n): return plural(n, "مقال واحد", "مقالان", "مقالات", "مقالاً")
def n_src(n): return plural(n, "مصدر واحد", "مصدران", "مصادر", "مصدراً")
def n_alert(n): return plural(n, "تنبيه واحد", "تنبيهان", "تنبيهات", "تنبيهاً")
def n_ev(n): return plural(n, "حدث واحد", "حدثان", "أحداث", "حدثاً")
def n_ed(n): return plural(n, "عدد واحد", "عددان", "أعداد", "عدداً")
def n_day(n): return plural(n, "يوم واحد", "يومان", "أيام", "يوماً")
def n_news(n): return plural(n, "خبر آخر", "خبران آخران", "أخبار أخرى", "خبراً آخر")
def n_month(n): return plural(n, "شهر واحد", "شهران", "أشهر", "شهراً")


LBL_AR = {"maroc": "المغرب", "cyber": "الأمن السيبراني", "ia": "الذكاء الاصطناعي والبيانات",
          "cloud": "السحابة والبنية التحتية", "biz": "الأعمال والسوق", "tech": "المنتجات والتكنولوجيا"}

MENU_LBL_AR = {"une": "الواجهة", "alertes": "التنبيهات", "essentiel": "الأهم", "maroc": "المغرب", "cyber": "سيبراني",
               "ia": "ذكاء اصطناعي", "cloud": "السحابة", "business": "الأعمال", "tech": "تكنولوجيا", "agenda": "الأجندة",
               "archives": "الأرشيف", "about": "من نحن"}

NEXT_AR = {"k": "اقرأ أيضاً", "go": "انتقل إلى: {t} ←", "alerts_n": "{n} من CERT-FR في عدد اليوم",
           "ev_n": "{n} مقبلة", "ess_n": "5 نقاط · قراءة في 3 دقائق", "eds_n": "{n}",
           "une_n": "{n} اليوم",
           "une": ("الواجهة", "الخبر الأبرز والأخبار التي تستحق المتابعة اليوم."),
           "alertes": ("التنبيهات الأمنية", "الثغرات المستغلّة والثغرات الحرجة التي يجب تصحيحها أولاً."),
           "essentiel": ("الأهم في 5 نقاط", "أخبار اليوم التي يجب تذكّرها، ولماذا تهمّ مسؤولي أنظمة المعلومات."),
           "maroc": ("المغرب الرقمي", "DGSSI والاتصالات ومراكز البيانات والاستثمار في المعلوميات والتحول الرقمي بالمغرب."),
           "cyber": ("الأمن السيبراني", "الثغرات والهجمات وتسريبات البيانات والهوية الرقمية."),
           "ia": ("الذكاء الاصطناعي والبيانات", "النماذج والوكلاء واستخدامات الذكاء الاصطناعي في المقاولات."),
           "cloud": ("السحابة والبنية التحتية", "السحابة ومراكز البيانات والعتاد والأنظمة والشبكات."),
           "business": ("الأعمال والسوق", "جولات التمويل والاستحواذات وسوق المعلوميات والتقنين."),
           "tech": ("المنتجات والتكنولوجيا", "البرمجيات والمنتجات والتكنولوجيا الموجّهة للعموم."),
           "agenda": ("الأحداث المقبلة في المعلوميات", "المعارض والمؤتمرات المقبلة في المعلوميات بالمغرب وفي العالم."),
           "archives": ("الأعداد", "كل الأعداد السابقة، يوماً بيوم."),
           "about": ("من نحن", "من يقف وراء Veille IT Maroc، والمنهجية والمصادر.")}


def page_text_ar(page, d, cat_label=None):
    if page == "une":
        return (f"أخبار المعلوميات والأمن السيبراني ليوم {d}", f"Veille IT Maroc: أخبار المعلوميات والأمن السيبراني ليوم {d}",
                "أهم أخبار المعلوميات والأمن السيبراني بالمغرب، يومياً: التنبيهات الأمنية والذكاء الاصطناعي والسحابة وسوق المعلوميات، ملخَّصة بالعربية.")
    if page == "essentiel":
        return ("الأهم في 5 نقاط", f"الأهم في 5 نقاط ليوم {d} | Veille IT Maroc",
                f"أهم 5 أخبار في المعلوميات والأمن السيبراني ليوم {d}، ولماذا تهمّ.")
    if page == "maroc":
        return ("المغرب الرقمي", f"المغرب الرقمي: أخبار يوم {d} | Veille IT Maroc",
                f"DGSSI والاتصالات ومراكز البيانات والاستثمار في المعلوميات والتحول الرقمي بالمغرب: أخبار يوم {d}.")
    l = cat_label
    return (l, f"{l}: أخبار يوم {d} | Veille IT Maroc", f"{l}: كل أخبار يوم {d}، ملخَّصة بالعربية.")


S_AR = {
    "home_aria": "Veille IT Maroc، الصفحة الرئيسية",
    "nav_today": "عدد اليوم", "nav_alerts": "التنبيهات", "nav_archives": "الأرشيف",
    "nav_about": "من نحن", "nav_contact": "اتصل بنا",
    "foot_tag": "أهم أخبار المعلوميات والأمن السيبراني بالمغرب، محيَّنة على مدار اليوم.",
    "foot_today": "عدد اليوم", "foot_alerts": "التنبيهات الأمنية", "foot_archives": "الأعداد السابقة",
    "foot_about": "من نحن", "foot_contact": "اتصل بنا واقتراحاتكم",
    "lang_aria": "اللغة",
    "why": "لماذا يهمّ هذا الخبر", "who": "المعنيّون", "action": "الإجراء الموصى به",
    "orig": "العنوان الأصلي: ", "happened": "ماذا حدث",
    "read_on": "اقرأ المقال كاملاً على {s} ↗", "share_li": "شارك على LinkedIn",
    "read_in_ed": "اقرأه في عدد اليوم", "related": "مقالات ذات صلة",
    "note_art": "العنوان والملخص من تحرير Veille IT Maroc انطلاقاً من مقال {s}، الذي يبقى هو المرجع.",
    "crumb_ed": "عدد {d}", "photo": "صورة: ",
    "time_fmt": "{d}، {h}:{m:02d}", "no": "العدد",
    "arch": "الأرشيف", "home_ed": "عدد اليوم →", "edition_no": "العدد {n}",
    "n_articles": "{n}", "n_sources": "{n}",
    "brief_k": "الموجز · {n} أخبار أساسية", "essential": "الأهم", "top": "الخبر الأبرز",
    "crit_alerts": "تنبيهات حرجة", "crit_of": "{a} من أصل {b} تنبيهات CERT-FR",
    "maroc_num": "المغرب الرقمي", "other_alerts": "تنبيهات أخرى من CERT-FR",
    "other_news": "أخبار أخرى من هذا العدد ({n})",
    "tg_active": "مستغلّة فعلياً", "tg_tent": "محاولات استغلال", "tg_poc": "إثبات مفهوم منشور",
    "tg_fix": "التصحيح متوفر", "tg_part": "تصحيح جزئي", "tg_nofix": "لا يوجد تصحيح",
    "products": "المنتجات:", "todo": "ما العمل:",
    "ed_title": "عدد {d} | Veille IT Maroc", "ed_desc": "أخبار المعلوميات والأمن السيبراني ليوم {d}: {t}",
    "tile_brief": "الموجز: {n} أخبار", "tile_crit1": " · تنبيه حرج واحد", "tile_critn": " · {n} تنبيهات حرجة",
    "tile_more": "+ {n}", "tile_read": "اقرأ العدد ←",
    "arch_title": "الأعداد | Veille IT Maroc", "arch_desc": "كل أعداد Veille IT Maroc، يوماً بيوم.",
    "arch_h1": "الأعداد",
    "arch_sub": "كل يوم: الخبر الأبرز والأهم. عدد اليوم موجود في <a href=\"../\">الصفحة الرئيسية</a>. انطلقت النسخة العربية يوم 10 دجنبر 2026؛ <a href=\"../../archives/\">الأعداد السابقة متوفرة بالفرنسية</a>.",
    "months_aria": "الأشهر",
    "about_title": "من نحن | Veille IT Maroc", "about_desc": "من يقف وراء Veille IT Maroc، والمنهجية والمصادر.",
    "contact_title": "اتصل بنا واقتراحاتكم | Veille IT Maroc",
    "contact_desc": "تواصلوا مع Veille IT Maroc: اقترحوا مصدراً، أو أبلغوا عن خبر أو خطأ.",
    "feed_desc": "أهم أخبار المعلوميات والأمن السيبراني بالمغرب، يومياً.",
    "edname_noon": "عدد منتصف النهار", "edname_morning": "موجز الصباح",
    "ag_title": "الأحداث المقبلة في المعلوميات | Veille IT Maroc",
    "ag_desc": "الأحداث المقبلة في المعلوميات والأمن السيبراني والذكاء الاصطناعي بالمغرب، والمواعيد الدولية الكبرى.",
    "ag_h1": "الأحداث المقبلة في المعلوميات", "ag_sub": "في المغرب والمواعيد الدولية الكبرى · آخر تحيين يوم {d}",
    "ag_ma": "في المغرب", "ag_int": "على الصعيد الدولي", "ag_now": "جارٍ الآن", "ag_site": "الموقع الرسمي ↗",
    "ag_none": "لم يُعلَن عن أي حدث في الوقت الحالي.",
    "ag_k": "أجندة المعلوميات · المغرب والعالم", "ag_next": "الموعد المقبل", "ag_cal": "أضف إلى التقويم", "ag_photo": "صورة:",
    "ag_today": "اليوم", "ag_tomorrow": "غداً", "ag_in_d": "بعد {n}", "ag_in_m": "بعد {n}",
    "ag_stats": "{n} · {m} في المغرب · {i} على الصعيد الدولي", "ag_months": "حسب الشهر", "ag_ma_tag": "المغرب",
    "ag_ma_sub": "معارض ومؤتمرات ولقاءات في المعلوميات تُنظَّم بالمغرب", "ag_int_sub": "المواعيد العالمية الكبرى التي تستحق المتابعة من المغرب",
    "ag_days": "أيام", "ag_day": "يوم",
    "ag_note": "التواريخ والأماكن مأخوذة من موقع المنظِّم أو من الصحافة: تحقّقوا منها في الموقع الرسمي قبل التنقل. هل لديكم حدث تودّون الإشارة إليه؟ <a href=\"contact.html\">راسلونا</a>.",
}

# Types d'événements de l'agenda
EV_TYPE_AR = {"cyber": "الأمن السيبراني", "ia": "الذكاء الاصطناعي", "telecom": "الاتصالات والهاتف المحمول", "salon": "معرض تكنولوجي",
              "sante": "الصحة الرقمية", "finance": "المالية الرقمية", "transfo": "التحول الرقمي", "dev": "المطوّرون",
              "entreprise": "الناشرون والسحابة"}

BANNER_AR = {"Kasbah des Oudayas et tour Mohammed VI, Rabat": "قصبة الأوداية وبرج محمد السادس، الرباط", "Tbourida (fantasia)": "التبوريدة (الفانتازيا)",
             "Illustration : hacker devant un ordinateur": "صورة توضيحية: قرصان أمام حاسوب", "Robot humanoïde": "روبوت شبيه بالإنسان",
             "Allée de serveurs d'un data center": "ممر خوادم في مركز بيانات", "Bandeau des cours de la Bourse": "شريط أسعار البورصة",
             "Ordinateur portable et smartphone": "حاسوب محمول وهاتف ذكي", "Jemaa el-Fna, Marrakech": "ساحة جامع الفنا، مراكش",
             "Salle de supervision": "قاعة مراقبة", "Koutoubia, Marrakech": "الكتبية، مراكش", "Mosquée Hassan II, Casablanca": "مسجد الحسن الثاني، الدار البيضاء",
             "Bab Mansour, Meknès": "باب منصور، مكناس", "Bab Bou Jeloud, Fès": "باب بوجلود، فاس", "Al Boraq, Tanger": "البراق، طنجة"}

FONTS_AR = ('<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700'
            '&family=Noto+Naskh+Arabic:wght@600;700&display=swap" rel="stylesheet">')

# Corrections de mise en page pour la lecture de droite à gauche (ajoutées aux pages arabes)
RTL_CSS = """<style>
/* ===== Version arabe : lecture de droite à gauche ===== */
html[lang=ar] body,html[lang=ar] body *{font-family:"IBM Plex Sans Arabic",Inter,system-ui,sans-serif!important;letter-spacing:0!important;text-transform:none!important}
html[lang=ar] h1,html[lang=ar] h2,html[lang=ar] h3,html[lang=ar] .serif,html[lang=ar] .ttl,html[lang=ar] .fbk b,html[lang=ar] .ess2 .num,html[lang=ar] .lt,html[lang=ar] .others summary,html[lang=ar] .evdt b{font-family:"Noto Naskh Arabic","IBM Plex Sans Arabic",Georgia,serif!important;font-weight:700}
html[lang=ar] body{line-height:1.75}
html[lang=ar] h1,html[lang=ar] h2,html[lang=ar] h3,html[lang=ar] .ttl,html[lang=ar] .lt{line-height:1.45}
html[lang=ar] .lead h3{line-height:1.35}
html[lang=ar] .kicker,html[lang=ar] .why dt,html[lang=ar] .why2 dt,html[lang=ar] .wh,html[lang=ar] footer h3,html[lang=ar] .rel h4,html[lang=ar] .next h2{font-size:13.5px}
html[lang=ar] .meta .src,html[lang=ar] .nx-src,html[lang=ar] .ref,html[lang=ar] .ess-mini .src,html[lang=ar] .cve,html[lang=ar] code{unicode-bidi:isolate}
html[lang=ar] .lang a,html[lang=ar] .lang b{direction:ltr}
html[lang=ar] .tagc{left:auto;right:10px}
html[lang=ar] .vis .credit{right:auto;left:8px;direction:ltr}
html[lang=ar] .ess2 .num{left:auto;right:18px}
html[lang=ar] .ess2 .first .num{right:auto;left:20px}
html[lang=ar] .why2 div{border-left:0;border-right:3px solid var(--slate);border-radius:4px 0 0 4px}
html[lang=ar] .why2 div:first-child{border-right-color:var(--red)}html[lang=ar] .why2 div:nth-child(3){border-right-color:#1f7a4d}
html[lang=ar] .chip b,html[lang=ar] .mthemes span b,html[lang=ar] .ag-months b{margin-left:0;margin-right:4px}
html[lang=ar] .alerts h2 small,html[lang=ar] .crit-b{margin-left:0;margin-right:8px}
html[lang=ar] .fbk svg{right:auto;left:-6%}
html[lang=ar] .next .fbk svg,html[lang=ar] .rel .fbk svg{left:50%}
html[lang=ar] .prose ul,html[lang=ar] .ed ul,html[lang=ar] .oth{padding-left:0;padding-right:18px}
html[lang=ar] .ab-hero::before,html[lang=ar] .author::before{right:auto;left:0;transform:scaleX(-1)}
html[lang=ar] .evty{left:auto;right:14px}html[lang=ar] .evdt{left:auto;right:16px}
html[lang=ar] [id=srcs]{direction:ltr;text-align:right}
@media(max-width:760px){html[lang=ar] .lang{margin-left:0;margin-right:auto}}
@media(prefers-reduced-motion:no-preference){html[lang=ar] dialog[open]{animation:slr .22s ease-out}@keyframes slr{from{transform:translateX(-40px);opacity:0}}}
</style>"""

# Les bandeaux photo des rubriques : dégradé inversé, légende à gauche
RTL_BANNER = ("html[lang=ar] body[data-page] #top::before,html[lang=ar] [class*=ph-]::before{right:auto!important;left:14px;text-align:left;direction:ltr}")

# Traduction du gabarit (template-v3.html) : mêmes phrases françaises que TPL_EN (i18n.py), en arabe.
TPL_AR_MAP = {
    "Veille IT Maroc : l'essentiel IT et cyber du Maroc, au quotidien": "Veille IT Maroc: أهم أخبار المعلوميات والأمن السيبراني بالمغرب، يومياً",
    "Alertes de sécurité, IA, cloud et marché IT : l'édition du __DATE__, résumée en français.": "التنبيهات الأمنية والذكاء الاصطناعي والسحابة وسوق المعلوميات: عدد __DATE__ ملخَّصاً بالعربية.",
    'content="fr_MA"': 'content="ar_MA"',
    '"inLanguage":"fr-MA"': '"inLanguage":"ar"',
    "L'essentiel IT et cyber du Maroc, au quotidien.": "أهم أخبار المعلوميات والأمن السيبراني بالمغرب، يومياً.",
    '</b> · N° __EDN__': '</b> · العدد __EDN__',
    'aria-label="Veille IT Maroc, accueil"': 'aria-label="Veille IT Maroc، الصفحة الرئيسية"',
    '<a href="a-propos.html">À propos</a>': '<a href="a-propos.html">من نحن</a>',
    "Articles lus aujourd'hui sur cet appareil": "المقالات المقروءة اليوم على هذا الجهاز",
    '<span id="progt">0 lu</span>': '<span id="progt">0 مقروء</span>',
    'Actualité mise à jour en continu ·': 'أخبار محيَّنة على مدار اليوم ·',
    'aria-label="À la une"': 'aria-label="الواجهة"',
    '<h2>À suivre</h2>': '<h2>للمتابعة</h2>',
    "<h2>L'essentiel en 5 points</h2>": "<h2>الأهم في 5 نقاط</h2>",
    "Ce qu'il faut retenir, et pourquoi · lecture 3 min": "ما يجب تذكّره، ولماذا · قراءة في 3 دقائق",
    "L'identité de Veille IT Maroc": "في صميم Veille IT Maroc",
    '<h2>Maroc numérique</h2>': '<h2>المغرب الرقمي</h2>',
    'Décisions de la DGSSI, télécoms et opérateurs, datacenters, investissements IT et transformation numérique nationale.':
        'قرارات المديرية العامة لأمن نظم المعلومات (DGSSI)، والاتصالات وفاعلوها، ومراكز البيانات، والاستثمار في المعلوميات، والتحول الرقمي الوطني.',
    'Newsletter gratuite': 'نشرة إخبارية مجانية',
    'Recevez « Le brief du matin » à 8 h': 'توصّلوا بـ«موجز الصباح» على الساعة 8',
    'Les actus IT et cyber du Maroc qui comptent, chaque matin dans votre boîte, en 5 minutes.':
        'أهم أخبار المعلوميات والأمن السيبراني بالمغرب، في بريدكم كل صباح، في 5 دقائق (النشرة بالفرنسية حالياً).',
    'placeholder="votre@email.ma"': 'placeholder="you@email.ma" dir="ltr"',
    'aria-label="Adresse e-mail"': 'aria-label="البريد الإلكتروني"',
    "Je m'abonne": "اشترك",
    'Gratuit, sans spam, désinscription en un clic.': 'مجانية، بلا رسائل مزعجة، وإلغاء الاشتراك بنقرة واحدة.',
    'placeholder="Rechercher (ex. CVE, Fortinet, DGSSI)" aria-label="Rechercher"': 'placeholder="ابحث (مثلاً CVE أو Fortinet أو DGSSI)" aria-label="بحث"',
    'Masquer les lus': 'إخفاء المقروء',
    "L'essentiel IT &amp; cyber du Maroc, mis à jour en continu.": "أهم أخبار المعلوميات والأمن السيبراني بالمغرب، محيَّنة على مدار اليوم.",
    '<a href="alertes/">Alertes de sécurité</a>': '<a href="alertes/">التنبيهات الأمنية</a>',
    'Éditions précédentes': 'الأعداد السابقة',
    'Contact et suggestions': 'اتصل بنا واقتراحاتكم',
    '<h3>Méthode</h3>': '<h3>المنهجية</h3>',
    "Les titres et résumés sont rédigés en français par Veille IT Maroc à partir des flux des sites ; l'article d'origine fait foi. Vos articles lus sont mémorisés sur cet appareil uniquement.":
        "تحرّر Veille IT Maroc العناوين والملخصات انطلاقاً من مواقع المصادر، بالفرنسية والإنجليزية والعربية، ويبقى المقال الأصلي هو المرجع. تُحفظ المقالات التي قرأتموها على هذا الجهاز فقط.",
    'aria-label="Lecture de l\'article"': 'aria-label="قراءة المقال"',
    'aria-label="Article précédent"': 'aria-label="المقال السابق"',
    'aria-label="Article suivant"': 'aria-label="المقال التالي"',
    'aria-label="Fermer">Fermer<': 'aria-label="إغلاق">إغلاق<',
    '["maroc","Maroc"],["cyber","Cybersécurité"],["ia","IA et données"],["cloud","Cloud et infrastructure"],["biz","Business et marché"],["tech","Produits et tech"]':
        '["maroc","المغرب"],["cyber","الأمن السيبراني"],["ia","الذكاء الاصطناعي والبيانات"],["cloud","السحابة والبنية التحتية"],["biz","الأعمال والسوق"],["tech","المنتجات والتكنولوجيا"]',
    '"il y a moins d\'une heure"': '"منذ أقل من ساعة"',
    "'il y a ' + h + ' h'": "'منذ ' + plu(h, 'ساعة', 'ساعتين', 'ساعات', 'ساعة')",
    "j === 1 ? 'hier' : 'il y a ' + j + ' jours'": "j === 1 ? 'أمس' : 'منذ ' + plu(j, 'يوم', 'يومين', 'أيام', 'يوماً')",
    '<span class="new">Nouveau</span>': '<span class="new">جديد</span>',
    'Photo : ${esc(i.ic || i.s)}': 'صورة: ${esc(i.ic || i.s)}',
    "c.textContent = 'Photo : ' + im.dataset.c": "c.textContent = 'صورة: ' + im.dataset.c",
    '<h2>Dernières actualités</h2><p>Les derniers articles de chaque rubrique</p>': '<h2>آخر الأخبار</h2><p>آخر المقالات في كل قسم</p>',
    '>Toute la rubrique →</a>': '>القسم كاملاً ←</a>',
    "<dt>Pourquoi c'est important</dt>": "<dt>لماذا يهمّ هذا الخبر</dt>",
    '<dt>Qui est concerné</dt>': '<dt>المعنيّون</dt>',
    '<dt>Action recommandée</dt>': '<dt>الإجراء الموصى به</dt>',
    "Également important aujourd'hui": "أخبار مهمة أخرى اليوم",
    'Les autres actus qui comptent pour un RSI, avec leur analyse': 'أخبار أخرى تهمّ مسؤولي أنظمة المعلومات، مع تحليلنا',
    "' articles de ' + sources.length + ' sources · ' + D.alerts.length + ' alertes CERT-FR · lecture de l\\'essentiel : 5 min.'": None,
    "'Ce qu\\'il faut retenir de l\\'édition du ' + DATE + ', et pourquoi · lecture 3 min'": "'ما يجب تذكّره من عدد ' + DATE + '، ولماذا · قراءة في 3 دقائق'",
    "' articles · édition du ' + DATE": None,
    "' articles de ' + nsrc(inCat(PCAT)) + ' sources · édition du ' + DATE": None,
    "(n > 1 ? ' nouvelles actus' : ' nouvelle actu') + ' depuis votre dernière visite'": None,
    'À la une · ${esc(LBL[lead.c])}': 'الخبر الأبرز · ${esc(LBL[lead.c])}',
    "[['dgssi', 'DGSSI et cyber nationale'], ['telecom', 'Télécoms et opérateurs'], ['dc', 'Datacenters et cloud'], ['invest', 'Investissements IT'], ['transfo', 'Transformation numérique']]":
        "[['dgssi', 'DGSSI والأمن السيبراني الوطني'], ['telecom', 'الاتصالات والفاعلون'], ['dc', 'مراكز البيانات والسحابة'], ['invest', 'الاستثمار في المعلوميات'], ['transfo', 'التحول الرقمي']]",
    "MTL[i.mt] || 'Maroc'": "MTL[i.mt] || 'المغرب'",
    "Pas d\\'actualité marocaine dans cette édition.": "لا توجد أخبار مغربية في هذا العدد.",
    "'Bientôt disponible'": "'قريباً'",
    "'Lancement prochainement : l\\'inscription ouvrira ici.'": "'إطلاق قريب: سيُفتح التسجيل هنا.'",
    'Toutes les sources': 'كل المصادر',
    '` · ${up} plus haut`': '` · ${up} أعلاه`',
    'Voir les ${g.length - shown.length} autres · ${l}': 'عرض ${g.length - shown.length} أخرى · ${l}',
    'Aucun article ne correspond à ces filtres.': 'لا يوجد أي مقال يطابق هذه المعايير.',
    "'Tout'": "'الكل'",
    "' lu' + (n > 1 ? 's' : '')": "' مقروء'",
    'Titre original : ${esc(i.to)}': 'العنوان الأصلي: <span dir="auto">${esc(i.to)}</span>',
    "Ce qui s\\'est passé": "ماذا حدث",
    "Lire l'article complet sur ${esc(i.s)} ↗": "اقرأ المقال كاملاً على ${esc(i.s)} ↗",
    'Partager sur LinkedIn': 'شارك على LinkedIn',
    '>Copier le lien</button>': '>نسخ الرابط</button>',
    '<h4>À lire aussi</h4>': '<h4>مقالات ذات صلة</h4>',
    "Titre et résumé rédigés par Veille IT Maroc. L'article d'origine fait foi.": "العنوان والملخص من تحرير Veille IT Maroc، ويبقى المقال الأصلي هو المرجع.",
    "'Lien copié'": "'تم نسخ الرابط'",
}

# Remplacements arabes faits AVANT TPL_AR_MAP (phrases entières avec accord du nombre, flèches, police)
TPL_AR_PRE = [
    ("<html lang=\"__LANG__\">", "<html lang=\"__LANG__\" dir=\"rtl\">"),
    ("&family=Source+Serif+4:opsz,wght@8..60,600&display=swap\" rel=\"stylesheet\">",
     "&family=Source+Serif+4:opsz,wght@8..60,600&display=swap\" rel=\"stylesheet\">\n" + FONTS_AR),
    ("</head>", RTL_CSS + "\n</head>"),
    ("  : PAGE === 'maroc' ? inCat('maroc').length + ' articles · édition du ' + DATE\n"
     "  : PCAT ? inCat(PCAT).length + ' articles de ' + nsrc(inCat(PCAT)) + ' sources · édition du ' + DATE\n"
     "  : $('stats').textContent + ' ' + items.length + ' articles de ' + sources.length + ' sources · ' + D.alerts.length + ' alertes CERT-FR · lecture de l\\'essentiel : 5 min.';",
     "  : PAGE === 'maroc' ? nArt(inCat('maroc').length) + ' · عدد ' + DATE\n"
     "  : PCAT ? nArt(inCat(PCAT).length) + ' من ' + nSrc(nsrc(inCat(PCAT))) + ' · عدد ' + DATE\n"
     "  : $('stats').textContent + ' ' + nArt(items.length) + ' من ' + nSrc(sources.length) + ' · ' + plu(D.alerts.length, 'تنبيه واحد', 'تنبيهان', 'تنبيهات', 'تنبيهاً') + ' من CERT-FR · الأهم في 5 دقائق.';"),
    ("n + (n > 1 ? ' nouvelles actus' : ' nouvelle actu') + ' depuis votre dernière visite'",
     "plu(n, 'خبر جديد', 'خبران جديدان', 'أخبار جديدة', 'خبراً جديداً') + ' منذ زيارتكم الأخيرة'"),
    ("<span>${all.length} article${all.length > 1 ? 's' : ''}", "<span>${nArt(all.length)}"),
    ('<button class="ib" id="prev" aria-label="Article précédent">←</button><button class="ib" id="nxt" aria-label="Article suivant">→</button>',
     '<button class="ib" id="prev" aria-label="Article précédent">→</button><button class="ib" id="nxt" aria-label="Article suivant">←</button>'),
    ("if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1);", "if (e.key === 'ArrowLeft') step(1); if (e.key === 'ArrowRight') step(-1);"),
    ("const PAGE = document.body.dataset.page", "const plu = (n, one, two, few, many) => n === 1 ? one : n === 2 ? two : (n % 100 >= 3 && n % 100 <= 10) ? n + ' ' + few : n + ' ' + many;\n"
                   "const nArt = n => plu(n, 'مقال واحد', 'مقالان', 'مقالات', 'مقالاً'), nSrc = n => plu(n, 'مصدر واحد', 'مصدران', 'مصادر', 'مصدراً');\nconst PAGE = document.body.dataset.page"),
]
