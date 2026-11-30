"""Slovak leaflet PDFs use the same chain layouts as the Czech ones but print prices with a decimal point ("0.89"); normalise to the comma
the layouts expect, then reuse akce.pdfparse unchanged."""
import copy
import re

from akce import pdfparse
from akce.layouts import LAYOUTS

_orig = pdfparse.spans_of


def _spans_of(page):
    out = _orig(page)
    for s in out:
        if re.fullmatch(r"\d{1,4}\.\d{1,2}", s.text):
            s.text = s.text.replace(".", ",")
    return out


pdfparse.spans_of = _spans_of


def layout(chain):
    L = copy.copy(LAYOUTS[chain])
    if chain == "kaufland":
        L.title_size = (8.8, 11)        # SK leaflets use 9 pt titles on small tiles
        L.detail_size = (5, 8.5)
    return L


def parse_pdf(path, chain, pages=None):
    return pdfparse.parse_pdf(path, layout(chain), pages)
