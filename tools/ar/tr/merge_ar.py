"""Fusionne les traductions arabes (tr/*.json) dans data.json, events.json et l'historique alertes.json d'un site.
Usage : python3 merge_ar.py DATA.json EVENTS.json [SITE_DIR]"""
import json, sys, os
H = os.path.dirname(os.path.abspath(__file__))
L = lambda f: json.load(open(os.path.join(H, f), encoding="utf-8"))
data_p, ev_p = sys.argv[1], sys.argv[2]
site = sys.argv[3] if len(sys.argv) > 3 else None
d = json.load(open(data_p, encoding="utf-8"))
items = L("items_ar.json"); n = 0
for it in d["items"]:
    tr = items.get(it["u"])
    if tr:
        it.update(tr); n += 1
al = L("alerts_ar.json"); by_t = {}
for k in ("alerts", "sec"):
    assert len(d[k]) == len(al[k]), k
    for a, tr in zip(d[k], al[k]):
        for f, v in tr.items(): a[f + "_ar"] = v
        by_t[a["t"]] = tr
json.dump(d, open(data_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ev = json.load(open(ev_p, encoding="utf-8")); evs = ev if isinstance(ev, list) else ev["events"]
for e, tr in zip(evs, L("events_ar.json")):
    e["lieu_ar"] = tr["lieu"]; e["r_ar"] = tr["r"]
    if "t" in tr: e["t_ar"] = tr["t"]
    if e.get("img"): e["img"]["alt_ar"] = tr["alt"]
json.dump(ev, open(ev_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{n}/{len(d['items'])} articles, {len(d['alerts'])} alertes, {len(d['sec'])} avis, {len(evs)} événements")
if site:
    p = os.path.join(site, "alertes", "alertes.json"); h = json.load(open(p, encoding="utf-8"))
    extra = L("alertes_hist_ar.json"); m = 0
    for e in h["entries"]:
        tr = extra.get(e.get("id")) or by_t.get(e.get("t"))
        if tr and e.get("src") != "CISA KEV":
            for f, v in tr.items(): e[f + "_ar"] = v
            m += 1
    json.dump(h, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"historique : {m} alertes non KEV traduites")
