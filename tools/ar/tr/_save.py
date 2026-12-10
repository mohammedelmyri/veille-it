"""Enregistre une série de traductions arabes (clé = rang dans data.json) dans tr/items_ar.json (clé = URL)."""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
def save(batch):
    d = json.load(open(os.path.join(HERE, "..", "data.json"), encoding="utf-8"))
    f = os.path.join(HERE, "items_ar.json")
    store = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
    for n, tr in batch.items():
        it = d["items"][int(n)]
        for k in tr: assert k in ("t", "r", "w", "q", "a"), k
        assert set(tr) >= {"t", "r"}, n
        assert ("w" in it) == ("w" in tr), (n, "w")
        store[it["u"]] = {k + "_ar": v for k, v in tr.items()}
    json.dump(store, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(store), "articles traduits")
