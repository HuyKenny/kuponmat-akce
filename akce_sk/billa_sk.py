"""Billa.sk weekly leaflet PDF (Publitas, URL + validity from the kuponmat.sk leaflet adapter) -> product deals.

Tile: title DINPro-Bold 9 pt (centred / right aligned), details DINPro-Regular 5.5-7 pt incl. the legally required
"predchádzajúca cena: 2,99 €", price Axiforma-Heavy 24 pt + 15.2 pt decimals, crossed old price Axiforma-Bold 8 + 5.2 pt,
"-48 %" badge. Kept only with the old price, a matching percentage and either the printed previous price equal to the
old price or the printed unit price confirming the promo price (akce_sk.tiles). "S kupónom v aplikácii", "BILLA Bonus",
"1 + 1" and from-prices ("od") are dropped.
    python -m akce_sk.billa_sk > /tmp/billa-sk-deals.json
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
    is_title=lambda s: s.font.startswith("DINPro-Bold") and 8.5 <= s.size <= 10.5,
    is_detail=lambda s: re.match(r"DINPro-(?:Regular|CondRegular)", s.font) is not None and 5 <= s.size <= 7.6,
    prices=Layout(chain="billa-sk", title_font="x", price_font=r"Axiforma-(?:Heavy|Bold)", min_price_size=7.5, main_size=20,
                  member_rx=r"(?!x)x"),
    need_old=True,
    prev_rx=re.compile(r"predchádzajúca cena:\s*(\d+,\d{2})\s*€"),
    extra_bad=re.compile(r"(?i)bonus"),
)


def parse(path, od, do, debug=False):
    return parse_pdf(path, CHAIN, od, do, debug)


if __name__ == "__main__":
    if len(sys.argv) > 1:      # dev: python -m akce_sk.billa_sk file.pdf 2026-12-09 2026-12-15
        import datetime as dt
        parse(sys.argv[1], dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3]), debug=True)
    else:
        json.dump(collect("billa", "Billa", parse), sys.stdout, ensure_ascii=False)
