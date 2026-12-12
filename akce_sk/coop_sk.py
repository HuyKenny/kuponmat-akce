"""COOP Jednota weekly leaflets (Adobe InDesign Publish PDFs, URL + validity from the kuponmat.sk leaflet adapter) -> deals.

Tile: title KorolevCondensed-Bold (black; the blue line above it is a label like "DOBRÁ CENA"), package in
KorolevCondensed-Medium on the same line, unit price "1 kg = 5,56 €" under it, price Aptly-Bold 38+ pt + decimals and
"26% zľava". COOP does not print the regular price, so old_price stays empty; a tile is kept only with the printed
percentage and the printed unit price confirming the promo price (akce_sk.tiles). App-coupon prices ("Cena s kupónom pre
Appkáčov" / "Cena bez kupónu"), loyalty-card prices and "zadarmo" bundles are dropped. Both national leaflets
(Potraviny/Supermarket/Tempo and Tempo) are read; regional ones are skipped by the adapter.
    python -m akce_sk.coop_sk > /tmp/coop-sk-deals.json
"""
from __future__ import annotations

import json
import re
import sys

from akce.layouts import Layout

from . import parse as _sk_parse  # noqa: F401  (SK decimal point -> comma for pdfparse)
from .letaky_sk import collect
from .tiles import Chain, parse_pdf

BLACK = {0x231F20, 0x000000}

CHAIN = Chain(
    is_title=lambda s: s.font == "KorolevCondensed-Bold" and 10.5 <= s.size <= 17 and s.color in BLACK,
    is_detail=lambda s: s.font in ("KorolevCondensed-Medium", "KorolevCondensed-Light") and 7.5 <= s.size <= 17 and s.color in BLACK,
    prices=Layout(chain="coop-sk", title_font="x", price_font=r"Aptly-Bold", min_price_size=12, main_size=30,
                  member_rx=r"(?!x)x"),
    need_old=False,
    need_pct=True,
)


def parse(path, od, do, debug=False):
    return parse_pdf(path, CHAIN, od, do, debug)


if __name__ == "__main__":
    if len(sys.argv) > 1:      # dev: python -m akce_sk.coop_sk file.pdf 2026-12-10 2026-12-16
        import datetime as dt
        parse(sys.argv[1], dt.date.fromisoformat(sys.argv[2]), dt.date.fromisoformat(sys.argv[3]), debug=True)
    else:
        json.dump(collect("coop", "COOP Jednota", parse), sys.stdout, ensure_ascii=False)
