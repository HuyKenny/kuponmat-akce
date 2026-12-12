"""Shared plumbing for Slovak leaflet-PDF collectors (Billa, Terno, COOP Jednota): current leaflets from the kuponmat.sk
leaflet adapters (scripts/kuponmat/letaky/adapters_sk, imported read-only), PDF download, page filter and output rows.

No AI and no OCR: everything comes from the PDF text layer. A row is kept only when the chain parser read the product
title, the promo price and a literal cross-check (printed unit price / printed previous price / printed percentage)
and the leaflet's validity comes from the chain's own page. Pages that print any other date (one-day offers, weekend
offers, longer-running actions) are skipped as a whole, so no item gets a validity it does not have.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

from .taxonomy import classify

LETAKY = Path("/home/kenny/ai/scripts/kuponmat/letaky")
UA = {"User-Agent": "Mozilla/5.0 (compatible; KuponmatAkce/1.0; +https://kuponmat.sk/)"}

# conditions that make the printed price not a plain shelf price (loyalty card / app coupon / free item / per-piece alt price)
NOT_PLAIN = re.compile(r"(?i)kupón|aplikáci|appkáč|kart(?:ou|y|a)\b|zadarmo|\b1\s*\+\s*1\b|\*\*|pri kúpe 1 (?:ks|bal)")


def leaflets(slug: str) -> list:
    """Current leaflets (Letak objects with pdf_url, od, do) of one chain, from its kuponmat.sk adapter."""
    import requests
    for p in (LETAKY, LETAKY / "adapters_sk"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    spec = importlib.util.spec_from_file_location(f"sk_adapter_{slug}", LETAKY / "adapters_sk" / f"{slug}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    s = requests.Session()
    s.headers.update(UA)
    today = dt.date.today()
    return [l for l in m.stahni(s) if l.pdf_url and l.od <= today <= l.do and (l.do - l.od).days <= 21]


def download(url: str, path: str) -> None:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=600) as r, open(path, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)


DATE = re.compile(r"(?<![\d,])(\d{1,2})[  ]?\.[  ]?(\d{1,2})[  ]?\.(?![\d,])")


def page_dates_ok(text: str, od: dt.date, do: dt.date) -> bool:
    """True when every date printed on the page is the leaflet's own start or end date."""
    ok = {(od.day, od.month), (do.day, do.month)}
    for line in text.split("\n"):
        for m in DATE.finditer(line):
            d, mo = int(m.group(1)), int(m.group(2))
            if 1 <= d <= 31 and 1 <= mo <= 12 and (d, mo) not in ok:
                return False
    return True


def rows(chain: str, label: str, items: list[dict], l) -> list[dict]:
    """Parser items -> loader rows (scripts/import-product-deals.ts in apps/kuponmat-sk)."""
    out = []
    for i in items:
        c = classify(i["nazev"])
        if not c:
            continue
        unit = " / ".join(x for x in (i.get("baleni"), i.get("podminka")) if x) or None
        out.append({"chain": chain, "product_slug": c[0], "product_name": c[1], "title": i["nazev"], "price": i["cena"],
                    "old_price": i.get("puvodni_cena"), "valid_from": l.od.isoformat(), "valid_to": l.do.isoformat(),
                    "unit": unit, "note": f"{label} – {i['nazev']}", "page": i["strana"]})
    return out


def collect(chain: str, label: str, parse) -> list[dict]:
    """parse(pdf_path, od, do) -> items; one broken leaflet does not stop the others."""
    out, seen = [], set()
    try:
        ls = leaflets(chain)
    except Exception as e:  # noqa: BLE001
        print(f"! {chain}: adapter failed: {e}", file=sys.stderr)
        return []
    for l in ls:
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:     # /tmp is RAM on Malina (COOP PDFs are 100-190 MB)
            try:
                download(l.pdf_url, f.name)
                items = parse(f.name, l.od, l.do)
            except Exception as e:  # noqa: BLE001
                print(f"! {chain} {l.titul}: {e}", file=sys.stderr)
                continue
        n = 0
        for r in rows(chain, label, items, l):
            k = (r["title"].lower(), r["price"], r["valid_from"])
            if k in seen:
                continue
            seen.add(k)
            out.append(r)
            n += 1
        print(f"{chain} {l.titul} {l.od}..{l.do}: {len(items)} tiles, {n} rows", file=sys.stderr)
    return out
