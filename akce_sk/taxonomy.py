"""Slovak product types for leaflet items: (slug, name, keywords on the normalised title). First match wins; no match = not published."""
from __future__ import annotations

import re
import unicodedata


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9% ]+", " ", s)).strip()


TYPES = [
    ("maslo", "Maslo", ["maslo", "masla"]),
    ("mlieko", "Mlieko", ["mlieko", "mlieka"]),
    ("jogurt", "Jogurt", ["jogurt", "jogurty"]),
    ("syr", "Syr", ["syr ", "syry", "tavene", "eidam", "gouda", "mozzarella", "parmezan", "camembert"]),
    ("vajcia", "Vajcia", ["vajcia", "vajce"]),
    ("kuracie-maso", "Kuracie mäso", ["kurac", "kurca", "kuraci"]),
    ("bravcove-maso", "Bravčové mäso", ["bravcov", "bravcove"]),
    ("hovadzie-maso", "Hovädzie mäso", ["hovadz", "mlete maso"]),
    ("salama-a-sunka", "Saláma a šunka", ["salama", "sunka", "slanina", "klobasa", "parky", "parok"]),
    ("ryby", "Ryby", ["losos", "pstruh", "ryba", "tuniak", "makrela", "filet z"]),
    ("ovocie", "Ovocie", ["jablk", "hrusk", "banan", "pomaranc", "mandarin", "citron", "hrozn", "ananas", "cucoriedk", "avokado", "kiwi"]),
    ("zelenina", "Zelenina", ["zemiak", "mrkva", "paprika", "paradajk", "uhork", "cibula", "cesnak", "kapusta", "karfiol", "salat", "brokolic", "cukina"]),
    ("pecivo", "Pečivo", ["chlieb", "rozok", "pecivo", "bageta", "donut", "taska", "croissant", "kolac"]),
    ("cokolada", "Čokoláda", ["cokolad", "milka", "orion", "tycinka", "bonbon", "oplatk"]),
    ("kava", "Káva", ["kava", "kavy", "espresso", "jacobs", "tchibo", "nescafe", "capsul"]),
    ("caj", "Čaj", [" caj", "caje"]),
    ("pivo", "Pivo", ["pivo", "pivo ", "kozel", "budvar", "zlaty bazant", "corgon", "smadny mnich", "radler"]),
    ("vino", "Víno", ["vino", "vina ", "prosecco", "sekt"]),
    ("destilaty", "Destiláty", ["vodka", "whisky", "rum ", "gin ", "borovicka", "liker", "koniak"]),
    ("napoje", "Nápoje", ["cola", "pepsi", "fanta", "sprite", "dzus", "minerálna", "mineralna", "voda", "limonada", "napoj"]),
    ("cestoviny-a-ryza", "Cestoviny a ryža", ["cestoviny", "ryza", "spagety", "testoviny"]),
    ("olej", "Olej", ["olej", "olivovy"]),
    ("pracie-prostriedky", "Pracie prostriedky", ["prasok na pranie", "pracie", "ariel", "persil", "perwoll", "avivaz", "kapsule na pranie", "silan"]),
    ("toaletny-papier", "Toaletný papier", ["toaletny papier", "papierove utierky", "papierove vreckovky", "zewa"]),
    ("kozmetika", "Kozmetika", ["sampon", "sprchovy", "krem", "zubna pasta", "dezodorant", "nivea", "dove", "gillette", "mydlo"]),
    ("pokrmy-pre-zvierata", "Krmivo pre zvieratá", ["krmivo", "granule", "pre psy", "pre macky", "whiskas", "pedigree"]),
    ("hracky", "Hračky", ["lego", "hracka", "plysov", "puzzle", "hra "]),
    ("kuchynske-potreby", "Kuchynské potreby", ["hrniec", "panvica", "wok", "plech", "forma na", "nuz", "pohar", "salka", "tanier", "pokrievk"]),
    ("kvety", "Kvety a rastliny", ["hviezda", "orchide", "kaktus", "kvet", "bonsaj", "kytica", "smrek"]),
]


NOT_FOOD = ("kavovar", "mlync", "varna kanvica", "hrnek", "sporak", "chladnicka", "pracka", "vysavac", "robot",
            # keyword traps seen in Billa/Terno/COOP leaflets: aftershave "voda", chips "zemiakove", fish "v oleji", deli salads
            "po holeni", "lupienk", "chips", "lokse", " oleji", "lahodkovy salat")


def classify(title: str) -> tuple[str, str] | None:
    t = " " + norm(title) + " "
    if any(b in t for b in NOT_FOOD):
        return None
    for slug, name, kws in TYPES:
        for k in kws:
            if " " + norm(k) in t:
                return slug, name
    return None
