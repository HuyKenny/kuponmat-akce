"""Kaufland.sk weekly leaflet PDFs (validity is in the file name, like the CZ adapter) -> product deals.
Only items with an official old price and a consistent printed percentage are kept (precision over volume).
    python -m akce_sk.kaufland_sk > data/sk/kaufland.json
"""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

from .parse import parse_pdf
from .taxonomy import classify

SRC = "https://predajne.kaufland.sk/letak.html"
BROWSER = Path("/home/kenny/ai/scripts/kuponmat/letaky/km-letaky-html.js")
NAME = re.compile(r"/Kaufland-(\d{2})-(\d{2})-(\d{4})-(\d{2})-(\d{2})-(\d{4})-(\d+)\.pdf$")


def pdf_urls() -> list[tuple[str, dt.date, dt.date]]:
    v = subprocess.run(["node", str(BROWSER), SRC, "5000"], capture_output=True, text=True, timeout=300)
    urls = sorted(set(re.findall(r"https://assets\.leaflets\.schwarz/leaflets/pdfs/[^\"'\s\\]+\.pdf", v.stdout)))
    today = dt.date.today()
    out = []
    for u in urls:
        m = NAME.search(u)
        if not m:
            continue
        d1, m1, y1, d2, m2, y2, _ = map(int, m.groups())
        a, b = dt.date(y1, m1, d1), dt.date(y2, m2, d2)
        if a <= today <= b and (b - a).days <= 14:      # weekly leaflets only, long brochures are not verified
            out.append((u, a, b))
    return out


def collect() -> list[dict]:
    out, seen = [], set()
    for url, a, b in pdf_urls():
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; KuponmatAkce/1.0)"}), timeout=120) as r:
                f.write(r.read())
            f.flush()
            items = parse_pdf(f.name, "kaufland")
        for i in items:
            old, pct, price = i.get("puvodni_cena"), i.get("sleva_pct"), i["cena"]
            if not old or not pct or old <= price or abs(round((1 - price / old) * 100) - pct) > 1:
                continue
            c = classify(i["nazev"])
            if not c:
                continue
            key = (i["nazev"], price, a)
            if key in seen:
                continue
            seen.add(key)
            unit = " / ".join(x for x in (i.get("baleni"), f"{i['jednotkova_cena']:.2f} €/{i['jednotka']}" if i.get("jednotkova_cena") else None) if x) or None
            out.append({"chain": "kaufland", "product_slug": c[0], "product_name": c[1], "title": i["nazev"], "price": price, "old_price": old,
                        "valid_from": a.isoformat(), "valid_to": b.isoformat(), "unit": unit, "note": f"Kaufland – {i['nazev']}"})
    return out


if __name__ == "__main__":
    json.dump(collect(), sys.stdout, ensure_ascii=False)
