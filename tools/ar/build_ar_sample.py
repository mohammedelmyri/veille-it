"""Génère l'exemple de version arabe (site/ar/) à partir des pages anglaises.

Usage : python3 tools/ar/build_ar_sample.py
Exemple uniquement : page d'accueil + 2 pages d'article, 23 articles traduits.
"""
import html, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import translations as T

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / 'site'
OUT = SITE / 'ar'

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700'
         '&family=Noto+Naskh+Arabic:wght@600;700&display=swap" rel="stylesheet">')

# Corrections droite-à-gauche, communes à toutes les pages arabes
RTL_CSS = """<style>
/* ===== Version arabe : lecture de droite à gauche ===== */
html[lang=ar] body,html[lang=ar] body *{font-family:"IBM Plex Sans Arabic",Inter,system-ui,sans-serif!important;letter-spacing:0!important;text-transform:none!important}
html[lang=ar] h1,html[lang=ar] h2,html[lang=ar] h3,html[lang=ar] .serif,html[lang=ar] .ttl,html[lang=ar] .fbk b,html[lang=ar] .ess2 .num{font-family:"Noto Naskh Arabic","IBM Plex Sans Arabic",Georgia,serif!important;font-weight:700}
html[lang=ar] body{line-height:1.75}
html[lang=ar] h1,html[lang=ar] h2,html[lang=ar] h3,html[lang=ar] .ttl{line-height:1.45}
html[lang=ar] .lead h3{line-height:1.35}
html[lang=ar] .kicker,html[lang=ar] .why dt,html[lang=ar] .why2 dt,html[lang=ar] .wh,html[lang=ar] footer h3,html[lang=ar] .rel h4,html[lang=ar] .next h2{font-size:13.5px}
html[lang=ar] .meta .src,html[lang=ar] .nx-src,html[lang=ar] .ref{direction:ltr;unicode-bidi:isolate}
html[lang=ar] .lang a,html[lang=ar] .lang b{direction:ltr}
html[lang=ar] .tagc{left:auto;right:10px}
html[lang=ar] .vis .credit{right:auto;left:8px;direction:ltr}
html[lang=ar] .ess2 .num{left:auto;right:18px}
html[lang=ar] .ess2 .first .num{right:auto;left:20px}
html[lang=ar] .why2 div{border-left:0;border-right:3px solid var(--slate);border-radius:4px 0 0 4px}
html[lang=ar] .why2 div:first-child{border-right-color:var(--red)}html[lang=ar] .why2 div:nth-child(3){border-right-color:#1f7a4d}
html[lang=ar] .chip b,html[lang=ar] .mthemes span b{margin-left:0;margin-right:4px}
html[lang=ar] .alerts h2 small,html[lang=ar] .crit-b{margin-left:0;margin-right:8px}
html[lang=ar] .fbk svg{right:auto;left:-6%}
html[lang=ar] .next .fbk svg,html[lang=ar] .rel .fbk svg{left:50%}
html[lang=ar] .prose ul{padding-left:0;padding-right:20px}
html[lang=ar] .ab-hero::before,html[lang=ar] .author::before{right:auto;left:0;transform:scaleX(-1)}
@media(max-width:760px){html[lang=ar] .lang{margin-left:0;margin-right:auto}}
@media(prefers-reduced-motion:no-preference){html[lang=ar] dialog[open]{animation:slr .22s ease-out}@keyframes slr{from{transform:translateX(-40px);opacity:0}}}
.demo{background:#e8a317;color:#10191e;text-align:center;font:600 14px/1.4 Inter,sans-serif!important;padding:8px 16px;direction:ltr}
.demo *{font-family:Inter,sans-serif!important}
</style>"""

FLAG_MA = ('<svg viewBox="0 0 30 20" aria-hidden="true"><rect width="30" height="20" fill="#c1272d"/>'
           '<path d="M15 5.2l1.76 5.42h-4.6l3.72-2.7-1.42 4.37L15 5.2zm0 0l-1.42 4.37 3.72 2.7h-4.6L15 5.2z" '
           'fill="none" stroke="#006233" stroke-width=".9"/></svg>')

DEMO_BANNER = ('<div class="demo" lang="fr">Exemple de test de la version arabe : seule cette page et '
               '23 articles sont traduits. Les autres liens mènent à la version française.</div>')


def sub1(s, old, new, count=1):
    """Remplacement strict : échoue si le texte n'est pas trouvé."""
    n = s.count(old)
    if n == 0:
        raise SystemExit(f'introuvable : {old[:80]!r}')
    if count and n != count:
        raise SystemExit(f'{n} occurrences (attendu {count}) : {old[:80]!r}')
    return s.replace(old, new)


def head_common(s, depth):
    s = re.sub(r'<html lang="en">', '<html lang="ar" dir="rtl">', s)
    s = sub1(s, '<meta property="og:locale" content="en_GB">', '<meta property="og:locale" content="ar_MA">')
    s = re.sub(r'<link rel="canonical"[^>]*>\n?', '', s)
    s = re.sub(r'<link rel="alternate" hreflang[^\n]*\n', '', s)
    s = sub1(s, '<meta name="theme-color"', '<meta name="robots" content="noindex">\n<meta name="theme-color"')
    s = sub1(s, '&display=swap" rel="stylesheet">', '&display=swap" rel="stylesheet">\n' + FONTS)
    s = sub1(s, '</head>', RTL_CSS + '\n</head>')
    return s


def lang_switch(s, fr_href, en_href):
    """FR / EN / AR : remplace le sélecteur de langue."""
    m = re.search(r'<div class="lang" role="group" aria-label="Language">(.*?)</div>', s, re.S)
    inner = m.group(1)
    svgs = re.findall(r'<svg.*?</svg>', inner, re.S)
    fr_svg, en_svg = svgs[0], svgs[1]
    new = (f'<div class="lang" role="group" aria-label="اللغة">'
           f'<a href="{fr_href}" hreflang="fr" lang="fr" title="Version française">{fr_svg}FR</a>'
           f'<a href="{en_href}" hreflang="en" lang="en" title="English version">{en_svg}EN</a>'
           f'<b aria-current="true" title="العربية">{FLAG_MA}ع</b></div>')
    return s[:m.start()] + new + s[m.end():]


NAV = [('Top story', 'الواجهة'), ('Alerts', 'التنبيهات'), ('Key points', 'الأهم'), ('Morocco', 'المغرب'),
       ('Cyber', 'سيبراني'), ('AI', 'ذكاء اصطناعي'), ('Cloud', 'السحابة'), ('Business', 'الأعمال'),
       ('Tech', 'تكنولوجيا'), ('Events', 'الأجندة'), ('Archives', 'الأرشيف'), ('About', 'من نحن')]


def nav_links(s, prefix_fr):
    m = re.search(r'<div class="links">(.*?)</div>', s, re.S)
    links = m.group(1)
    for en, ar in NAV:
        links = links.replace(f'>{en}</a>', f'>{ar}</a>')
    # liens vers les pages françaises (non traduites), sauf l'accueil arabe
    links = re.sub(r'href="(?:\.\./)?\.?/?"', 'href="__HOME__"', links)
    links = re.sub(r'href="(?:\.\./)?([a-z][^"]*)"', lambda mm: f'href="{prefix_fr}{mm.group(1)}"', links)
    return s[:m.start(1)] + links + s[m.end(1):]


def footer(s, home, fr):
    s = sub1(s, "<p>Morocco's IT &amp; cyber essentials, updated throughout the day.</p>",
             '<p>أهم أخبار المعلوميات والأمن السيبراني بالمغرب، محيَّنة على مدار اليوم.</p>')
    for en, ar in [('Security alerts', 'التنبيهات الأمنية'), ('Past editions', 'الأعداد السابقة'), ('About', 'من نحن'),
                   ('Contact and suggestions', 'اتصل بنا واقتراحاتكم'), ("Today&#x27;s edition", 'عدد اليوم'), ("Today's edition", 'عدد اليوم')]:
        if f'>{en}</a>' not in s: continue
        s = re.sub(r'(<div class="flinks">.*?)>' + re.escape(en) + '</a>', lambda mm: mm.group(1) + '>' + ar + '</a>', s, flags=re.S)
    m = re.search(r'<div class="flinks">(.*?)</div>', s, re.S)
    fl = re.sub(r'href="(?:\.\./)?\.?/?"', f'href="{home}"', m.group(1))
    fl = re.sub(r'href="(?:\.\./)?([a-z][^":]*)"', lambda mm: f'href="{fr}{mm.group(1)}"', fl)
    return s[:m.start(1)] + fl + s[m.end(1):]


# ---------------------------------------------------------------- accueil
def build_index():
    s = (SITE / 'en' / 'index.html').read_text()
    fr = (SITE / 'index.html').read_text()
    jfr = json.loads(re.search(r'<script id="data"[^>]*>(.*?)</script>', fr, re.S).group(1))
    m = re.search(r'(<script id="data"[^>]*>)(.*?)(</script>)', s, re.S)
    D = json.loads(m.group(2))
    by_en = {i['id']: i for i in D['items']}
    by_fr = {i['id']: i for i in jfr['items']}
    items = []
    for k in T.ORDER:
        i = dict(by_en[k])
        tr = T.ITEMS[k]
        f = by_fr[k]
        i['to'] = f.get('to') or f['t']          # titre d'origine (langue de la source)
        for key in ('t', 'r', 'w', 'q', 'a'):
            i.pop(key, None)
            if key in tr:
                i[key] = tr[key]
        assert ('w' in f) == ('w' in tr), k
        items.append(i)
    D['items'] = items
    data = json.dumps(D, ensure_ascii=False).replace('</', '<\\/')
    s = s[:m.start(2)] + data + s[m.end(2):]

    s = head_common(s, 1)
    s = re.sub(r'<title>.*?</title>', f'<title>Veille IT Maroc: أخبار المعلوميات والأمن السيبراني ليوم {T.DATE}</title>', s)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="Veille IT Maroc: أهم أخبار المعلوميات والأمن السيبراني بالمغرب، يومياً">', s)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="التنبيهات الأمنية والذكاء الاصطناعي والسحابة وسوق المعلوميات: عدد {T.DATE} ملخَّصاً بالعربية.">', s)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="https://veilleitmaroc.veilleitmaroc.workers.dev/ar/">', s)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="أهم أخبار المعلوميات والأمن السيبراني بالمغرب، يومياً: التنبيهات الأمنية والذكاء الاصطناعي والسحابة وسوق المعلوميات، ملخَّصة بالعربية.">', s)
    s = s.replace('"inLanguage":"en"', '"inLanguage":"ar"').replace('"url":"https://veilleitmaroc.veilleitmaroc.workers.dev/en/"', '"url":"https://veilleitmaroc.veilleitmaroc.workers.dev/ar/"').replace('"description":"Morocco\'s IT and cyber essentials, every day."', '"description":"أهم أخبار المعلوميات والأمن السيبراني بالمغرب، يومياً."')
    s = sub1(s, '<link rel="alternate" type="application/rss+xml" title="Veille IT Maroc" href="feed.xml">\n', '')

    # nav
    s = sub1(s, '<body class="pending" data-page="une">', '<body class="pending" data-page="une">\n' + DEMO_BANNER)
    s = sub1(s, 'aria-label="Veille IT Maroc, home"', 'aria-label="Veille IT Maroc، الصفحة الرئيسية"')
    s = sub1(s, '<nav class="nav" aria-label="Sections">', '<nav class="nav" aria-label="الأقسام">')
    s = nav_links(s, '../').replace('href="__HOME__"', 'href="./"')
    s = lang_switch(s, '../', '../en/')
    s = sub1(s, 'title="Articles read today on this device"><span id="progt">0 read</span>',
             'title="المقالات المقروءة اليوم على هذا الجهاز"><span id="progt">0 مقروء</span>')

    rep = [
        ('<p class="edition"><b>Morning brief</b> · No. 009</p>', '<p class="edition"><b>موجز الصباح</b> · العدد 009</p>'),
        ('<h1>IT and cyber news for Thursday 10 December 2026</h1>', f'<h1>أخبار المعلوميات والأمن السيبراني ليوم {T.DATE}</h1>'),
        ('<p class="sub" id="stats">Updated throughout the day ·</p>', '<p class="sub" id="stats">أخبار محيَّنة على مدار اليوم ·</p>'),
        ('<section class="hero" id="une" aria-label="Top story">', '<section class="hero" id="une" aria-label="الواجهة">'),
        ('<h2>Up next</h2>', '<h2>للمتابعة</h2>'),
        ('<h2>5 things to know</h2><p>What to remember, and why · 3 min read</p>', '<h2>الأهم في 5 نقاط</h2><p>ما يجب تذكّره، ولماذا · قراءة في 3 دقائق</p>'),
        ('<h2>Also important today</h2><p>The other stories that matter to IT managers, with our analysis</p>', '<h2>أخبار مهمة أخرى اليوم</h2><p>أخبار أخرى تهمّ مسؤولي أنظمة المعلومات، مع تحليلنا</p>'),
        ('<p class="k">At the heart of Veille IT Maroc</p><h2>Digital Morocco</h2><p>DGSSI decisions, telecoms and operators, data centres, IT investment and Morocco&#x27;s digital transformation.</p>',
         '<p class="k">في صميم Veille IT Maroc</p><h2>المغرب الرقمي</h2><p>قرارات المديرية العامة لأمن نظم المعلومات (DGSSI)، والاتصالات وفاعلوها، ومراكز البيانات، والاستثمار في المعلوميات، والتحول الرقمي الوطني.</p>'),
        ('<h2>Latest news</h2><p>The latest stories in each section</p>', '<h2>آخر الأخبار</h2><p>آخر المقالات في كل قسم</p>'),
        ('<p class="k">Free newsletter</p><h2>Get the morning brief at 8 am</h2><p>The Moroccan IT and cyber news that matters, in your inbox every morning, in 5 minutes (newsletter in French).</p>',
         '<p class="k">نشرة إخبارية مجانية</p><h2>توصّلوا بـ«موجز الصباح» على الساعة 8</h2><p>أهم أخبار المعلوميات والأمن السيبراني بالمغرب، في بريدكم كل صباح، في 5 دقائق (النشرة بالفرنسية حالياً).</p>'),
        ('placeholder="you@email.ma" aria-label="Email address"', 'placeholder="you@email.ma" aria-label="البريد الإلكتروني" dir="ltr"'),
        ('<button id="nlb">Subscribe</button>', '<button id="nlb">اشترك</button>'),
        ('<p class="fine" id="nlm">Free, no spam, one-click unsubscribe.</p>', '<p class="fine" id="nlm">مجانية، بلا رسائل مزعجة، وإلغاء الاشتراك بنقرة واحدة.</p>'),
        ('placeholder="Search (e.g. CVE, Fortinet, DGSSI)" aria-label="Search"', 'placeholder="ابحث (مثلاً CVE أو Fortinet أو DGSSI)" aria-label="بحث"'),
        ('<select id="src" aria-label="Source">', '<select id="src" aria-label="المصدر">'),
        ('<input type="checkbox" id="hide"> Hide read</label>', '<input type="checkbox" id="hide"> إخفاء المقروء</label>'),
        ('aria-label="Read next"', 'aria-label="اقرأ أيضاً"'),
        ('<p class="nx-k">Read next</p><h2><a href="alertes/">Security alerts</a></h2><p>Exploited flaws and critical vulnerabilities to patch first.</p><p class="nx-n">8 CERT-FR alerts in today&#x27;s edition</p><a class="nx-go" href="alertes/">Go to Security alerts →</a>',
         '<p class="nx-k">اقرأ أيضاً</p><h2><a href="../alertes/">التنبيهات الأمنية</a></h2><p>الثغرات المستغلّة والثغرات الحرجة التي يجب تصحيحها أولاً.</p><p class="nx-n">8 تنبيهات من CERT-FR في عدد اليوم</p><a class="nx-go" href="../alertes/">انتقل إلى التنبيهات الأمنية ←</a>'),
        ('<div><h3>Sources</h3><p id="srcs">', '<div><h3>المصادر</h3><p id="srcs" dir="ltr" style="text-align:right">'),
        ("<div><h3>Method</h3><p>Headlines and summaries are written by Veille IT Maroc from the sites&#x27; feeds, in French and English; the original article is the reference. Articles you have read are remembered on this device only.</p></div>",
         '<div><h3>المنهجية</h3><p>تحرّر Veille IT Maroc العناوين والملخصات انطلاقاً من مواقع المصادر، ويبقى المقال الأصلي هو المرجع. تُحفظ المقالات التي قرأتموها على هذا الجهاز فقط.</p></div>'),
        ('<dialog id="rd" aria-label="Article reader">', '<dialog id="rd" aria-label="قراءة المقال">'),
        ('<button class="ib" id="prev" aria-label="Previous article">←</button><button class="ib" id="nxt" aria-label="Next article">→</button>',
         '<button class="ib" id="prev" aria-label="المقال السابق">→</button><button class="ib" id="nxt" aria-label="المقال التالي">←</button>'),
        ('<button class="ib" id="cls" aria-label="Close">Close</button>', '<button class="ib" id="cls" aria-label="إغلاق">إغلاق</button>'),
    ]
    for a, b in rep:
        if a not in s:
            a = a.replace('&#x27;', "'")
        s = sub1(s, a, b)
    for en, ar in T.ALERTS.items():
        s = sub1(s, f'</span>{en}</a>', f'</span>{ar}</a>')
    s = re.sub(r'(<ol class="nx-list">.*?</ol>)', lambda mm: mm.group(1).replace('href="alertes/"', 'href="../alertes/"'), s, flags=re.S)
    s = footer(s, './', '../')

    # ------------------------------------------------ script de la page
    js = [
        ("DATE = 'Thursday 10 December 2026'", f"DATE = '{T.DATE}'"),
        ('const CATS = [["maroc","Morocco"],["cyber","Cybersecurity"],["ia","AI and data"],["cloud","Cloud and infrastructure"],["biz","Business and market"],["tech","Products and tech"]];',
         'const CATS = ' + json.dumps(T.CATS, ensure_ascii=False) + ';\n'
         "/* accords du nombre en arabe : 1, 2, 3 à 10, 11 et plus */\n"
         "const plu = (n, one, two, few, many) => n === 1 ? one : n === 2 ? two : (n % 100 >= 3 && n % 100 <= 10) ? n + ' ' + few : n + ' ' + many;\n"
         "const nArt = n => plu(n, 'مقال واحد', 'مقالان', 'مقالات', 'مقالاً');\n"
         "const nSrc = n => plu(n, 'مصدر واحد', 'مصدران', 'مصادر', 'مصدراً');\n"
         "const AR_PAGES = new Set(" + json.dumps(T.PAGES) + ");\n"
         "const apage = id => AR_PAGES.has(id) ? 'a/' + id + '.html' : '../a/' + id + '.html';"),
        ('''if (h < 1) return "less than an hour ago"; if (h < 24) return h + ' h ago';
  const j = Math.round(h / 24); return j === 1 ? 'yesterday' : j + ' days ago';''',
         '''if (h < 1) return 'منذ أقل من ساعة'; if (h < 24) return 'منذ ' + plu(h, 'ساعة', 'ساعتين', 'ساعات', 'ساعة');
  const j = Math.round(h / 24); return j === 1 ? 'أمس' : 'منذ ' + plu(j, 'يوم', 'يومين', 'أيام', 'يوماً');'''),
        ("'<span class=\"new\">New</span>'", "'<span class=\"new\">جديد</span>'"),
        ("c.textContent = 'Photo: ' + im.dataset.c", "c.textContent = 'صورة: ' + im.dataset.c"),
        ('<span class="credit">Photo: ${esc(i.ic || i.s)}</span>` : \'\';\n  return `<span class="vis c-',
         '<span class="credit">صورة: ${esc(i.ic || i.s)}</span>` : \'\';\n  return `<span class="vis c-'),
        ('<span class="credit">Photo: ${esc(i.ic || i.s)}</span>` : \'\';\n  return `<span class="vis">',
         '<span class="credit">صورة: ${esc(i.ic || i.s)}</span>` : \'\';\n  return `<span class="vis">'),
        ('<dl class="why"><dt>Why it matters</dt>', '<dl class="why"><dt>لماذا يهمّ هذا الخبر</dt>'),
        ('`<dt>Who is affected</dt><dd>${esc(i.q)}</dd>`', '`<dt>المعنيّون</dt><dd>${esc(i.q)}</dd>`'),
        ('`<dt>Recommended action</dt><dd>${esc(i.a)}</dd>`', '`<dt>الإجراء الموصى به</dt><dd>${esc(i.a)}</dd>`'),
        ('<dl class="why2"><div><dt>Why it matters</dt>', '<dl class="why2"><div><dt>لماذا يهمّ هذا الخبر</dt>'),
        ('`<div><dt>Who is affected</dt>', '`<div><dt>المعنيّون</dt>'),
        ('`<div><dt>Recommended action</dt>', '`<div><dt>الإجراء الموصى به</dt>'),
        ('href="a/${i.id}.html" data-id', 'href="${apage(i.id)}" data-id'),
        ("""$('stats').textContent = PAGE === 'essentiel' ? 'What to remember from the edition of ' + DATE + ', and why · 3 min read'
  : PAGE === 'maroc' ? inCat('maroc').length + ' articles · edition of ' + DATE
  : PCAT ? inCat(PCAT).length + ' articles from ' + nsrc(inCat(PCAT)) + ' sources · edition of ' + DATE
  : $('stats').textContent + ' ' + items.length + ' articles from ' + sources.length + ' sources · ' + D.alerts.length + ' CERT-FR alerts · key points in 5 min.';""",
         """$('stats').textContent = PAGE === 'essentiel' ? 'ما يجب تذكّره من عدد ' + DATE + '، ولماذا · قراءة في 3 دقائق'
  : PAGE === 'maroc' ? nArt(inCat('maroc').length) + ' · عدد ' + DATE
  : PCAT ? nArt(inCat(PCAT).length) + ' من ' + nSrc(nsrc(inCat(PCAT))) + ' · عدد ' + DATE
  : $('stats').textContent + ' ' + nArt(items.length) + ' من ' + nSrc(sources.length) + ' · ' + D.alerts.length + ' تنبيهات من CERT-FR · الأهم في 5 دقائق.';"""),
        
        ("n + (n > 1 ? ' new stories' : ' new story') + ' since your last visit'", "plu(n, 'خبر جديد', 'خبران جديدان', 'أخبار جديدة', 'خبراً جديداً') + ' منذ زيارتكم الأخيرة'"),
        ('<span class="kicker">Top story · ${esc(LBL[lead.c])}</span>', '<span class="kicker">الخبر الأبرز · ${esc(LBL[lead.c])}</span>'),
        ("const MT = [['dgssi', 'DGSSI and national cyber'], ['telecom', 'Telecoms and operators'], ['dc', 'Data centres and cloud'], ['invest', 'IT investment'], ['transfo', 'Digital transformation']];",
         'const MT = ' + json.dumps(T.MT, ensure_ascii=False) + ';'),
        ("esc(MTL[i.mt] || 'Morocco')", "esc(MTL[i.mt] || 'المغرب')"),
        ("'<p class=\"empty\">No Moroccan news in this edition.</p>'", "'<p class=\"empty\">لا توجد أخبار مغربية في هذا العدد.</p>'"),
        ("$('nlb').textContent = 'Coming soon';", "$('nlb').textContent = 'قريباً';"),
        ("$('nlm').textContent = 'Launching soon: sign-up will open here.';", "$('nlm').textContent = 'إطلاق قريب: سيُفتح التسجيل هنا.';"),
        ("'<option value=\"\">All sources</option>'", "'<option value=\"\">كل المصادر</option>'"),
        ('<a href="${OLD[k === \'maroc\' ? \'maroc-num\' : k]}">Whole section →</a>', '<a href="../${OLD[k === \'maroc\' ? \'maroc-num\' : k]}">القسم كاملاً ←</a>'),
        ("<span>${all.length} article${all.length > 1 ? 's' : ''}${up ? ` · ${up} above` : ''}</span>", "<span>${nArt(all.length)}${up ? ` · ${up} أعلاه` : ''}</span>"),
        ('>See ${g.length - shown.length} more · ${l}</button>', '>عرض ${g.length - shown.length} أخرى · ${l}</button>'),
        ("'<p class=\"empty\">No article matches these filters.</p>'", "'<p class=\"empty\">لا يوجد أي مقال يطابق هذه المعايير.</p>'"),
        ("[['', 'All']].concat(CATS)", "[['', 'الكل']].concat(CATS)"),
        ("${k ? l : 'All'}", "${k ? l : 'الكل'}"),
        ("$('progt').textContent = n + ' / ' + items.length + ' read';", "$('progt').textContent = n + ' / ' + items.length + ' مقروء';"),
        ("const page = new URL('a/' + i.id + '.html', location.href.split('#')[0]).href;", "const page = new URL(apage(i.id), location.href.split('#')[0]).href;"),
        ('<p class="orig" style="margin:8px 0 0">Original title: ${esc(i.to)}</p>', '<p class="orig" style="margin:8px 0 0">العنوان الأصلي: <span dir="auto">${esc(i.to)}</span></p>'),
        ("'<p class=\"wh\">What happened</p>'", "'<p class=\"wh\">ماذا حدث</p>'"),
        ('>Read the full article on ${esc(i.s)} ↗</a>', '>اقرأ المقال كاملاً على ${esc(i.s)} ↗</a>'),
        ('>Share on LinkedIn</a>', '>شارك على LinkedIn</a>'),
        ('>Copy link</button>', '>نسخ الرابط</button>'),
        ('<h4>Related</h4>', '<h4>مقالات ذات صلة</h4>'),
        ('<p class="note">Headline and summary written by Veille IT Maroc. The original article is the reference.</p>',
         '<p class="note">العنوان والملخص من تحرير Veille IT Maroc، ويبقى المقال الأصلي هو المرجع.</p>'),
        ("if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1);", "if (e.key === 'ArrowLeft') step(1); if (e.key === 'ArrowRight') step(-1);"),
        ("e.target.textContent = 'Link copied';", "e.target.textContent = 'تم نسخ الرابط';"),
    ]
    for a, b in js:
        s = sub1(s, a, b, count=0)
    s = s.replace('<script src="../assets/art.js', '<script src="../assets/art.js')
    leftovers = re.findall(r"'(?:[A-Z][a-z]+ ){1,}[a-z]+'", s.split('<script id="data"')[0])
    OUT.mkdir(exist_ok=True)
    (OUT / 'index.html').write_text(s)
    return D


# ---------------------------------------------------------------- articles
# mois tels qu'on les écrit au Maroc
MOIS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'ماي', 'يونيو', 'يوليوز', 'غشت', 'شتنبر', 'أكتوبر', 'نونبر', 'دجنبر']


def date_ar(d):
    y, m, j, hh, mm = int(d[:4]), int(d[5:7]), int(d[8:10]), d[11:13], d[14:16]
    return f'{j} {MOIS[m - 1]} {y}، {hh}:{mm}'


def build_article(k, D):
    s = (SITE / 'en' / 'a' / f'{k}.html').read_text()
    by = {i['id']: i for i in D['items']}
    i = by[k]
    lbl = dict(T.CATS)
    s = head_common(s, 2)
    t, r = html.escape(i['t']), html.escape(i['r'])
    s = re.sub(r'<title>.*?</title>', f'<title>{t} | Veille IT Maroc</title>', s)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{r}">', s)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{t} | Veille IT Maroc">', s)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{r}">', s)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="https://veilleitmaroc.veilleitmaroc.workers.dev/ar/a/{k}.html">', s)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', s, flags=re.S)
    s = sub1(s, '<body>', '<body>\n' + DEMO_BANNER)
    s = sub1(s, 'aria-label="Veille IT Maroc, home"', 'aria-label="Veille IT Maroc، الصفحة الرئيسية"')
    s = sub1(s, '<nav class="nav" aria-label="Sections">', '<nav class="nav" aria-label="الأقسام">')
    s = nav_links(s, '../../').replace('href="__HOME__"', 'href="../"')
    s = lang_switch(s, f'../../a/{k}.html', f'../../en/a/{k}.html')

    cat_page = {'maroc': 'maroc.html', 'cyber': 'cyber.html', 'ia': 'ia.html', 'cloud': 'cloud.html', 'biz': 'business.html', 'tech': 'tech.html'}[i['c']]
    vis = re.search(r'<main class="band"><div class="page">.*?(<span class="vis.*?<span class="tagc">[^<]*</span></span>)', s, re.S).group(1)
    vis = vis.replace("'Photo: '", "'صورة: '").replace("&#39;Photo: &#39;", "&#39;صورة: &#39;").replace('<span class="credit">Photo: ', '<span class="credit">صورة: ')
    why = ''
    if i.get('w'):
        why = (f'<dl class="why"><dt>لماذا يهمّ هذا الخبر</dt><dd>{html.escape(i["w"])}</dd>'
               f'<dt>المعنيّون</dt><dd>{html.escape(i["q"])}</dd>'
               f'<dt>الإجراء الموصى به</dt><dd>{html.escape(i["a"])}</dd></dl>')
    rel = [x for x in D['items'] if x['c'] == i['c'] and x['id'] != k][:3]
    rel_html = ''.join(
        f'<a class="open" href="../#{x["id"]}"><span class="vis c-{x["c"]}"><img src="{html.escape(x["i"])}" alt="" loading="lazy" referrerpolicy="no-referrer" '
        f'data-f="{html.escape(x.get("fi", ""))}" onerror="if(this.dataset.f){{this.src=this.dataset.f;this.dataset.f=\'\'}}else this.remove()"><span class="tagc">{html.escape(lbl[x["c"]])}</span></span>'
        f'<span><span class="ttl">{html.escape(x["t"])}</span><div class="meta"><span class="src">{html.escape(x["s"])}</span></div></span></a>'
        for x in rel)
    main = f'''<main class="band"><div class="page">
<p class="crumb"><a href="../">عدد {T.DATE}</a> ‹ <a href="../../{cat_page}">{lbl[i['c']]}</a></p>
{vis}
<span class="kicker">{lbl[i['c']]}</span>
<h1>{t}</h1>
<div class="meta"><span class="src">{html.escape(i['s'])}</span><span>{date_ar(i['d'])}</span></div>
<p class="orig" style="margin:6px 0 0">العنوان الأصلي: <span dir="auto">{html.escape(i['to'])}</span></p>
<p class="wh">ماذا حدث</p><p class="sum">{r}</p>
{why}
<p style="margin:22px 0 0"><a class="go" href="{html.escape(i['u'])}" target="_blank" rel="noopener">اقرأ المقال كاملاً على {html.escape(i['s'])} ↗</a></p>
<div class="share"><a href="https://www.linkedin.com/sharing/share-offsite/?url=https://veilleitmaroc.veilleitmaroc.workers.dev/ar/a/{k}.html" target="_blank" rel="noopener">شارك على LinkedIn</a><a href="../#{k}">اقرأه في عدد اليوم</a></div>
<div class="rel"><h4>مقالات ذات صلة</h4>{rel_html}</div>
<p class="note">العنوان والملخص من تحرير Veille IT Maroc انطلاقاً من مقال {html.escape(i['s'])}، الذي يبقى هو المرجع.</p>
</div></main>'''
    s = re.sub(r'<main class="band">.*?</main>', lambda _: main, s, flags=re.S)
    s = footer(s, '../', '../../')
    (OUT / 'a').mkdir(parents=True, exist_ok=True)
    (OUT / 'a' / f'{k}.html').write_text(s)


if __name__ == '__main__':
    D = build_index()
    for k in T.PAGES:
        build_article(k, D)
    print('ok:', OUT)
