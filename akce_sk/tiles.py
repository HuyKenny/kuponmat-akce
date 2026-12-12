"""Leaflet tiles from the PDF text layer, paired by literal cross-checks instead of by position alone (no AI, no OCR).

Slovak leaflets (Billa, Terno, COOP Jednota) do not keep tiles in content-stream order and their titles sit left of,
above or below the price, so a nearest-neighbour pairing would mix products up. Here a product is a *text column*:
title lines with the detail lines stacked right under them (package, "1 kg = 8,760 €", "predchádzajúca cena: 2,99 €").
A column is paired with a price cluster only when a number printed in the column confirms that price:
  * the printed unit price x package size gives the promo price (``akce.units.consistent``), or
  * the printed "previous price" equals the crossed-out price of the cluster.
Price clusters come from ``akce.pdfparse.build_prices`` (big integer + superscript decimals, small old price, -NN %).
When the chain prints an old price, the printed percentage must agree with it. Anything else is dropped.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Callable

import pymupdf

from akce import pdfparse
from akce.layouts import Layout
from akce.units import FACT, parse_details, qty_range

from .letaky_sk import NOT_PLAIN, page_dates_ok


@dataclass
class Chain:
    is_title: Callable                      # span -> bool
    is_detail: Callable                     # span -> bool
    prices: Layout                          # price font / sizes for pdfparse.build_prices
    need_old: bool = True                   # chain prints the regular price: require it + a matching percentage
    need_pct: bool = True
    prev_rx: re.Pattern | None = None       # printed previous price in the detail lines (must equal the crossed price)
    prev_accepts: bool = True               # a matching previous price alone confirms the pair (else only vetoes)
    caps_titles: bool = False
    max_dist: float = 220.0                 # column <-> price cluster, points
    skip_title: Callable = lambda t: False
    extra_bad: re.Pattern | None = None     # chain-specific tile text that disqualifies a tile
    min_pct_size: float = 9.0               # "-31 %" badge; smaller "82%" / "40 %" in titles is not a discount


@dataclass
class Line:
    spans: list
    title: bool

    @property
    def x0(self): return min(s.x0 for s in self.spans)
    @property
    def x1(self): return max(s.x1 for s in self.spans)
    @property
    def y0(self): return min(s.y0 for s in self.spans)
    @property
    def y1(self): return max(s.y1 for s in self.spans)
    @property
    def size(self): return max(s.size for s in self.spans)

    def text(self, kind=None):
        ss = [s for s in self.spans if kind is None or getattr(s, "_kind", None) == kind]
        return pdfparse.clean(" ".join(s.text for s in sorted(ss, key=lambda s: s.x0)))


@dataclass
class Column:
    lines: list = field(default_factory=list)

    @property
    def box(self):
        return (min(l.x0 for l in self.lines), min(l.y0 for l in self.lines), max(l.x1 for l in self.lines), max(l.y1 for l in self.lines))

    @property
    def title(self):
        return pdfparse.clean(" ".join(l.text("t") for l in self.lines if l.text("t")))

    @property
    def details(self):
        return pdfparse.clean(" • ".join(l.text("d") for l in self.lines if l.text("d")))


def _lines(spans, C: Chain) -> list[Line]:
    keep = []
    for s in spans:
        if C.is_title(s):
            s._kind = "t"
        elif C.is_detail(s):
            s._kind = "d"
        else:
            continue
        keep.append(s)
    keep.sort(key=lambda s: (round(s.y0, 0), s.x0))
    lines: list[Line] = []
    for s in keep:
        for l in lines:
            last = max(l.spans, key=lambda x: x.x1)
            if abs(s.y0 - l.y0) < max(1.5, s.size * 0.25) and -2 <= s.x0 - last.x1 < max(s.size, last.size) * 1.2:
                l.spans.append(s)
                break
        else:
            lines.append(Line([s], False))
    for l in lines:
        l.title = any(s._kind == "t" for s in l.spans)
    return lines


def _overlap(a, b):
    return min(a.x1, b.x1) - max(a.x0, b.x0)


def _columns(lines: list[Line]) -> list[Column]:
    """Title lines + the lines stacked right below them (same column, no gap)."""
    lines = sorted(lines, key=lambda l: (l.y0, l.x0))
    used, cols = set(), []
    for i, l in enumerate(lines):
        if i in used or not l.title:
            continue
        col, last, had_detail = Column([l]), l, False
        used.add(i)
        for j in range(i + 1, len(lines)):
            if j in used:
                continue
            m = lines[j]
            gap = m.y0 - last.y1
            if gap > max(4.0, last.size * 0.9):
                if m.y0 > last.y1 + 40:
                    break
                continue
            if gap < -3 or _overlap(m, last) < min(m.x1 - m.x0, last.x1 - last.x0) * 0.3:
                continue
            if m.title and had_detail and not any(s._kind == "d" for s in m.spans):
                break                       # a title after details = the next tile
            col.lines.append(m)
            used.add(j)
            had_detail = had_detail or any(s._kind == "d" for s in m.spans)
            last = m
        cols.append(col)
    return cols


def _dist(box, p):
    x0, y0, x1, y1 = box
    dx = max(x0 - p.x1, 0, p.x0 - x1)
    dy = max(y0 - p.y1, 0, p.y0 - y1)
    return math.hypot(dx, dy)


def _near(spans, p, k=1.6):
    r = p.size * k
    return [s for s in spans if p.x0 - r <= s.cx <= p.x1 + r and p.y0 - r * 0.8 <= s.cy <= p.y1 + r * 0.8]


def _from_price(near, spans) -> bool:
    """A lone "od" next to the price = from-price over several variants (the "OD 2 KS" multi-buy label is not one)."""
    for s in near:
        if s.text.strip().lower() == "od":
            if not any(o is not s and abs(o.cy - s.cy) < s.size * 0.6 and 0 <= o.x0 - s.x1 < s.size * 2 and re.match(r"\d", o.text.strip()) for o in spans):
                return True
    return False


SK_UNIT = re.compile(r"(\d+(?:,\d+)?)\s*(kg|g|ml|l|ks)\s*=\s*(\d+(?:,\d{1,3})?)\s*€")


def unit_ok(price: float, details: str, baleni: str | None) -> bool:
    """The first printed unit price ("1 kg = 8,760 €", up to 3 decimals) x the single package size == the promo price,
    within the rounding of the printed unit price."""
    m = SK_UNIT.search(details)
    q = qty_range(baleni)
    if not m or not q or q[0] != q[1]:
        return False
    uq, uu, up = float(m.group(1).replace(",", ".")), m.group(2).lower(), float(m.group(3).replace(",", "."))
    jedn, f = FACT[uu]
    if jedn != q[2] or uq <= 0:
        return False
    per = up / (uq / f)                      # price per kg / l / ks
    dec = len(m.group(3).split(",")[1]) if "," in m.group(3) else 0
    tol = 0.006 + q[0] * (0.5 * 10 ** -dec) * f / uq     # promo price is rounded to cents, unit price to `dec` decimals
    return abs(per * q[0] - price) <= tol + 1e-9


def _sentence(t: str) -> str:
    keep = {"XXL", "XL", "BIO", "UHT", "WC", "DIA", "LED"}
    ws = [w if (w in keep or re.search(r"\d", w)) else w.lower() for w in t.split()]
    t = " ".join(ws)
    return t[:1].upper() + t[1:]


def parse_pdf(path: str, C: Chain, od, do, debug=False) -> list[dict]:
    doc = pymupdf.open(path)
    out = []
    for pi, page in enumerate(doc):
        if not page_dates_ok(page.get_text(), od, do):
            if debug:
                print(f"  page {pi + 1}: other dates, skipped")
            continue
        spans = pdfparse.spans_of(page)
        for s in spans:
            s.text = s.text.replace(" ", " ").replace(" ", " ")
        pct = re.compile(r"[-−]?\s*\d{1,2}\s*%?")
        pspans = [s for s in spans if re.search(C.prices.price_font, s.font)
                  and not (pct.fullmatch(s.text.strip()) and "%" in s.text and s.size < C.min_pct_size)]
        prices = pdfparse.build_prices(pspans, C.prices)
        cols = [c for c in _columns(_lines(spans, C)) if len(c.title) >= 3]
        cand = []
        for c in cols:
            info = parse_details(c.details)
            prev = None
            if C.prev_rx:
                m = C.prev_rx.search(c.details)
                prev = float(m.group(1).replace(",", ".")) if m else None
            for p in prices:
                d = _dist(c.box, p)
                if d > C.max_dist:
                    continue
                olds = sorted({q.value for q in p.others if q.value > p.value})
                old = olds[0] if len(olds) == 1 else None
                ok_unit = unit_ok(p.value, c.details, info["baleni"])
                ok_prev = prev is not None and old is not None and abs(prev - old) < 0.005
                if prev is not None and not ok_prev:
                    continue                 # the tile prints another previous price: not this cluster
                if ok_unit or (ok_prev and C.prev_accepts):
                    cand.append((d, c, p, old, info, "unit" if ok_unit else "prev"))
        # greedy by distance, each column and each price used once
        cand.sort(key=lambda x: x[0])
        used_c, used_p = set(), set()
        for d, c, p, old, info, how in cand:
            if id(c) in used_c or id(p) in used_p:
                continue
            used_c.add(id(c))
            used_p.add(id(p))
            ns = _near(spans, p)
            near = " ".join(s.text for s in ns)
            text = f"{c.title} {c.details} {near}"
            why = None
            if NOT_PLAIN.search(text) or (C.extra_bad and C.extra_bad.search(text)):
                why = "condition"
            elif _from_price(ns, spans) or re.search(r"(?i)=\s*od\b", c.details):
                why = "from-price"
            elif C.need_old and not old:
                why = "no old price"
            elif C.need_pct and not p.discount:
                why = "no percentage"
            elif old and p.discount and abs(round((1 - p.value / old) * 100) - p.discount) > 1:
                why = "percentage mismatch"
            elif old and not p.discount:
                why = "no percentage"
            title = re.sub(r"^[*\s]+|[*\s]+$", "", c.title)
            title = re.sub(r"\s*\*+\s*", " ", title).strip()
            if C.caps_titles and title.upper() == title:
                title = _sentence(title)
            if not why and C.skip_title(title):
                why = "skip title"
            if debug:
                print(f"  p{pi + 1:<3} {'OK ' if not why else '-- '}{p.value:7.2f} {old or '':>6} {p.discount or '':>3}% [{how}] {title[:45]:45} | {c.details[:70]} {'' if not why else '<' + why}")
            if why:
                continue
            m = re.search(r"(?i)pri kúpe od (\d+)\s*(ks|bal)", c.details)
            out.append({"nazev": title, "cena": p.value, "puvodni_cena": old if C.need_old else None, "sleva_pct": p.discount,
                        "baleni": info["baleni"], "podminka": f"pri kúpe od {m.group(1)} {m.group(2)}" if m else None,
                        "detail": c.details, "strana": pi + 1})
    return out
