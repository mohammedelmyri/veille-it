#!/usr/bin/env python3
"""Héberge les photos des articles avec le site, en petit format.

Le site affiche des photos chargées directement depuis une douzaine de sites
(TechCrunch, BleepingComputer, Wikimedia…), souvent en grande taille (jusqu'à
500 Ko pièce). Ce script, lancé par GitHub Actions après chaque édition :
  1. relève dans site/**/*.html les adresses des photos (src, data-f, srcset,
     url(...) et champs "i" / "fi" des données des pages) ;
  2. télécharge chaque photo, la réduit (800 px de large, 1280 px pour les
     bandeaux) et l'enregistre en WebP dans site/img/p/<empreinte>.webp ;
  3. remplace l'adresse d'origine par /img/p/<empreinte>.webp dans les pages ;
  4. supprime les photos de site/img/p/ qui ne sont plus utilisées.
Une photo impossible à télécharger garde son adresse d'origine (le site
garde alors son repli habituel). Les photos déjà hébergées ne sont pas
retéléchargées.

Usage : python3 tools/photos/localize.py site
"""
import concurrent.futures as cf
import hashlib
import html
import io
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request

from PIL import Image

SITE = sys.argv[1] if len(sys.argv) > 1 else "site"
OUT = os.path.join(SITE, "img", "p")
PREFIX = "/img/p/"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
SKIP_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com", "veilleitmaroc.", "netlify.app")
# Wikimedia exige un User-Agent qui identifie le robot et limite le débit
# (https://meta.wikimedia.org/wiki/User-Agent_policy) : on s'identifie et on y va doucement.
BOT_UA = os.environ.get("PHOTOS_UA") or "VeilleITMaroc-photos/1.0 (https://github.com/mohammedelmyri/veille-it; GitHub Actions)"
MAX_BYTES = 15 * 1024 * 1024

# Contextes où une adresse est une photo (le groupe 2 est l'adresse).
ATTR = re.compile(r'(\b(?:src|data-f)=")(https://[^"]+)(")')
SRCSET = re.compile(r'(\bsrcset=")([^"]+)(")')
CSSURL = re.compile(r'(url\(["\']?)(https://[^"\')]+)(["\']?\))')
JSONF = re.compile(r'("(?:i|fi)":\s*")(https://(?:[^"\\]|\\.)+)(")')


def key(u):
    return hashlib.sha1(u.encode()).hexdigest()[:16] + ".webp"


def wanted(u):
    host = u.split("/")[2] if u.count("/") >= 2 else ""
    return u.startswith("https://") and not any(h in host for h in SKIP_HOSTS)


def collect(text, acc):
    for m in ATTR.finditer(text):
        acc.add(html.unescape(m.group(2)))
    for m in SRCSET.finditer(text):
        for part in html.unescape(m.group(2)).split(","):
            u = part.strip().split(" ")[0]
            if u.startswith("https://"):
                acc.add(u)
    for m in CSSURL.finditer(text):
        acc.add(html.unescape(m.group(2)))
    for m in JSONF.finditer(text):
        try:
            acc.add(json.loads('"' + m.group(2) + '"'))
        except ValueError:
            pass


WM_LOCK = threading.Lock()


def download(u):
    wm = "wikimedia.org" in u.split("/")[2]
    headers = {"User-Agent": BOT_UA if wm else UA, "Accept": "image/avif,image/webp,image/*,*/*;q=0.8"}
    for attempt in range(4):
        try:
            if wm:  # une requête à la fois, espacées
                with WM_LOCK:
                    time.sleep(1)
                    with urllib.request.urlopen(urllib.request.Request(u, headers=headers), timeout=25) as r:
                        return r.read(MAX_BYTES + 1)
            with urllib.request.urlopen(urllib.request.Request(u, headers=headers), timeout=25) as r:
                return r.read(MAX_BYTES + 1)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503) or attempt == 3:
                raise
            wait = e.headers.get("Retry-After", "")
            time.sleep(min(int(wait), 30) if wait.isdigit() else 5 * (attempt + 1))


def fetch(u):
    """Télécharge et réduit une photo. Renvoie (u, nom de fichier ou None, message)."""
    name = key(u)
    path = os.path.join(OUT, name)
    if os.path.exists(path):
        return u, name, "déjà là"
    try:
        data = download(u)
        if len(data) > MAX_BYTES:
            return u, None, "trop lourde"
        im = Image.open(io.BytesIO(data))
        im.load()
        if getattr(im, "n_frames", 1) > 1:
            im.seek(0)
        width = 1280 if "/1280px-" in u else 760
        if im.width > width:
            im = im.resize((width, max(1, round(im.height * width / im.width))), Image.LANCZOS)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGBA" if "transparency" in im.info or im.mode in ("LA", "PA") else "RGB")
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=62, method=6)
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(buf.getvalue())
        os.replace(tmp, path)
        return u, name, f"{len(data) // 1024} Ko -> {buf.tell() // 1024} Ko"
    except Exception as e:  # photo introuvable, bloquée ou illisible : on garde l'adresse d'origine
        return u, None, f"échec ({type(e).__name__}: {str(e)[:80]})"


def rewrite(text, mapping):
    def attr(m):
        u = html.unescape(m.group(2))
        return m.group(1) + (PREFIX + mapping[u] if u in mapping else m.group(2)) + m.group(3)

    def srcset(m):
        parts = []
        for part in m.group(2).split(","):
            bits = part.strip().split(" ", 1)
            u = html.unescape(bits[0])
            if u in mapping:
                bits[0] = PREFIX + mapping[u]
            parts.append(" ".join(bits))
        return m.group(1) + ", ".join(parts) + m.group(3)

    def jsonf(m):
        try:
            u = json.loads('"' + m.group(2) + '"')
        except ValueError:
            return m.group(0)
        return m.group(1) + (PREFIX + mapping[u] if u in mapping else m.group(2)) + m.group(3)

    text = ATTR.sub(attr, text)
    text = SRCSET.sub(srcset, text)
    text = CSSURL.sub(attr, text)
    return JSONF.sub(jsonf, text)


def main():
    os.makedirs(OUT, exist_ok=True)
    pages = []
    for root, _, files in os.walk(SITE):
        pages += [os.path.join(root, f) for f in files if f.endswith(".html")]
    urls = set()
    for p in pages:
        with open(p, encoding="utf-8") as f:
            collect(f.read(), urls)
    urls = sorted(u for u in urls if wanted(u))
    print(f"[photos] {len(pages)} pages, {len(urls)} photos externes")

    mapping, fails = {}, 0
    with cf.ThreadPoolExecutor(8) as ex:
        for u, name, msg in ex.map(fetch, urls):
            if name:
                mapping[u] = name
            else:
                fails += 1
            if msg != "déjà là":
                print(f"[photos] {msg} : {u[:110]}")
    print(f"[photos] {len(mapping)} hébergées, {fails} gardent leur adresse d'origine")

    changed = 0
    for p in pages:
        with open(p, encoding="utf-8") as f:
            old = f.read()
        new = rewrite(old, mapping)
        if new != old:
            with open(p, "w", encoding="utf-8") as f:
                f.write(new)
            changed += 1
    print(f"[photos] {changed} pages mises à jour")

    used = set()
    for p in pages:
        with open(p, encoding="utf-8") as f:
            used.update(re.findall(re.escape(PREFIX) + r"([0-9a-f]{16}\.webp)", f.read()))
    removed = 0
    for name in os.listdir(OUT):
        if name not in used:
            os.remove(os.path.join(OUT, name))
            removed += 1
    total = sum(os.path.getsize(os.path.join(OUT, n)) for n in os.listdir(OUT))
    print(f"[photos] {removed} photos inutilisées supprimées ; {len(os.listdir(OUT))} photos, {total // 1024} Ko au total")


if __name__ == "__main__":
    main()
