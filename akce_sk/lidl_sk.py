"""Lidl.sk discounted products straight from the shop's own pages (Nuxt data in the HTML, same technique as the CZ Penny source).
Only items that carry an official old price / discount are kept; the product type is the last segment of Lidl's own category path.
    python -m akce_sk.lidl_sk > data/sk/lidl.json
Polite: robots.txt of lidl.sk allows these pages, 1 s between requests, no login, no bypassing.
"""
from __future__ import annotations

import datetime as dt
import json
import re
import sys
import time
import urllib.request

BASE = "https://www.lidl.sk"
UA = {"User-Agent": "Mozilla/5.0 (compatible; KuponmatAkce/1.0; +https://kuponmat.sk/)", "Accept-Language": "sk-SK,sk;q=0.9"}


def get(url: str) -> str:
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except Exception as e:  # noqa: BLE001
        print(f"! {url}: {e}", file=sys.stderr)
        return ""


def nuxt_products(t: str) -> list[dict]:
    m = re.search(r'id="__NUXT_DATA__"[^>]*>(.*?)</script>', t, re.S)
    if not m:
        return []
    a = json.loads(m.group(1))

    def r(i, d=0):
        v = a[i] if isinstance(i, int) and 0 <= i < len(a) else i
        if d > 8:
            return v
        if isinstance(v, dict):
            return {k: r(x, d + 1) for k, x in v.items()}
        if isinstance(v, list) and v and v[0] in ("Reactive", "ShallowReactive", "Ref", "ShallowRef"):
            return r(v[1], d + 1)
        if isinstance(v, list):
            return [r(x, d + 1) for x in v]
        return v
    return [r(i) for i, v in enumerate(a) if isinstance(v, dict) and "productId" in v]


def slugify(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def pages() -> list[str]:
    home = get(BASE + "/")
    return sorted(set(re.findall(r'href="(/c/[a-z0-9-]+(?:/[a-z0-9-]+)?/a1\d{7})"', home)))


def collect() -> list[dict]:
    today = dt.date.today().isoformat()
    out, seen = [], set()
    for p in pages():
        t = get(BASE + p)
        time.sleep(1.0)
        for d in nuxt_products(t):
            pid = d.get("productId")
            if pid in seen:
                continue
            pr = d.get("price") or {}
            price = pr.get("price")
            disc = pr.get("discount") or {}
            old = disc.get("deletedPrice")
            if not price or not old or float(old) <= float(price):
                continue
            end = (pr.get("endDate") or "")[:10]
            if end and end < today:
                continue
            cat = (d.get("category") or "").split("/")
            leaf = cat[-1].strip() if len(cat) > 1 else ""
            if not leaf:
                continue
            seen.add(pid)
            out.append({
                "chain": "lidl", "product_name": leaf, "product_slug": slugify(leaf)[:80],
                "title": d.get("fullTitle") or d.get("title") or "",
                "price": float(price), "old_price": float(old),
                "valid_from": (pr.get("startDate") or today)[:10], "valid_to": end or None,
                "url": BASE + (d.get("canonicalUrl") or ""), "note": "Lidl.sk – ponuka z e-shopu",
            })
    return out


if __name__ == "__main__":
    json.dump(collect(), sys.stdout, ensure_ascii=False)
