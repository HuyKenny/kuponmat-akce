"""Terno weekly leaflet PDF (Publitas, URL + validity from the kuponmat.sk leaflet adapter) -> product deals.

Tile: title GothamRounded-Bold 8 pt in CAPITALS at the top left, details GothamRounded-Book 7-8 pt ("250 g, balené",
"1 kg = 8,760 €"), price bottom right GothamRounded-Bold 33/40 pt + decimals, old price 11.6/14 pt + decimals, "-31" "%".
Kept only with the old price, a matching percentage and the printed unit price confirming the promo price
(akce_sk.tiles). Loyalty-card prices ("CENA S TERNO KARTOU"), "1+1 ZADARMO" and two-price multi-buy tiles are dropped.
    python -m akce_sk.terno_sk > /tmp/terno-sk-deals.json
"""
from __future__ import annotations

import json
import re
import sys

from akce.layouts import Layout

from . import parse as _sk_parse  # noqa: F401  (SK decimal point -> comma for pdfparse)
from .letaky_sk import collect
from .tiles import Chain, parse_pdf

CHAIN = Chain(
    is_title=lambda s: s.font == "GothamRounded-Bold" and 7.5 <= s.size <= 9 and s.color == 0,
    is_detail=lambda s: s.font.startswith("GothamRounded-Book") and 6 <= s.size <= 8.5 and s.color == 0,
    prices=Layout(chain="terno-sk", title_font="x", price_font=r"GothamRounded-Bold", min_price_size=9, main_size=25,
                  member_rx=r"(?!x)x"),
    need_old=True,
    prev_rx=re.compile(r"(?:^|•)\s*(\d+,\d{2})\s*€\s*$"),   # small "1,49 €" line = the regular price
    prev_accepts=False,
    caps_titles=True,
    extra_bad=re.compile(r"(?i)terno kart|cena pri kúpe \d"),
)


def parse(path, od, do, debug=False):
    return parse_pdf(path, CHAIN, od, do, debug)


if __name__ == "__main__":
    if len(sys.argv) > 1:      # dev: python -m akce_sk.terno_sk file.pdf 2026-12-10 2026-12-16
        import datetime as dt
        parse(sys.argv[1], dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3]), debug=True)
    else:
        json.dump(collect("terno", "Terno", parse), sys.stdout, ensure_ascii=False)
