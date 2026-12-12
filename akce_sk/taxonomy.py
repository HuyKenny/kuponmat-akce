"""Slovak product types for leaflet items: (slug, name, keywords on the normalised title). First match wins; no match = not published."""
from __future__ import annotations

import re
import unicodedata


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9% ]+", " ", s)).strip()


TYPES = [
    ("maslo", "Maslo", ["maslo ", "masla "]),
    ("mlieko", "Mlieko", ["mlieko", "mlieka"]),
    ("jogurt", "Jogurt", ["jogurt", "jogurty"]),
    ("syr", "Syr", ["syr ", "syry", "tavene", "eidam", "gouda", "mozzarella", "parmezan", "camembert", "leerdammer", "ementa",
                    "cheddar", "bryndz", "hermelin", "romadur", "parenic", "mascarpone", "cottage", "philadelphia", "tvaroz",
                    "old amsterdam", "madeland", "bergader"]),
    ("tvaroh", "Tvaroh", ["tvaroh "]),
    ("smotana", "Smotana a šľahačka", ["smotana ", "slahack"]),
    ("vajcia", "Vajcia", ["vajcia", "vajce"]),
    ("natierky", "Nátierky a paštéty", ["natierk", "pastet", "lucina"]),
    ("kuracie-maso", "Kuracie mäso", ["kurac", "kurca", "kuraci"]),
    ("hydina", "Hydina (kačica, hus, morka)", ["kacic", "kacac", "husac", "husa ", "morcac", "morka", "sliepk"]),
    ("bravcove-maso", "Bravčové mäso", ["bravcov", "bravcove", "krkovic"]),
    ("hovadzie-maso", "Hovädzie mäso", ["hovadz", "mlete maso", "sirloin", "wagyu"]),
    ("salama-a-sunka", "Saláma a šunka", ["salama", "sunka", "slanina", "klobas", "parky", "parok", "jaternic", "pecienk", "chorizo",
                                          "huspenin", "hermin", "salam"]),
    ("ryby", "Ryby", ["losos", "pstruh", "ryba", "tuniak", "makrela", "filet z", "filety z", "tresk", "zubac", "sumcek", "krevet",
                      "kapor", "zavinac", "file "]),
    ("slane-snacky", "Slané snacky a orechy", ["lupienk", "chips", "chrumk", "arasid", "popcorn", "lays", "krekr", "snack", "orech", "mandl"]),
    ("ovocie", "Ovocie", ["jablk", "hrusk", "banan", "pomaranc", "mandarin", "citron", "hrozn", "ananas", "cucoriedk", "avokado", "kiwi",
                          "malin", "marhule "]),
    ("zelenina", "Zelenina", ["zemiak", "mrkva", "paprika", "paradajk", "uhork", "cibula", "cesnak", "kapusta", "karfiol", "salat", "brokolic",
                              "cukina", "petrzlen", "zeler ", "rajciak", "hliv", "zeleninova zmes", "fazul"]),
    ("cokolada", "Čokoláda", ["cokolad", "milka", "orion", "tycinka", "bonbon", "oplatk"]),
    ("sladkosti", "Sladkosti a sušienky", ["susienk", "oblatk", "piskot", "cukrik", "pralink", "medovnik", "pernik", "truffles", "raffaello",
                                            "after eight", "keks", "vanilkove rozky", "linecke", "medove platy"]),
    ("dezerty", "Dezerty a zmrzlina", ["dezert", "puding", "tiramisu", "profiterol", "tartufo", "viennetta", "zmrzlin", "mrazeny krem"]),
    ("pecivo", "Pečivo", ["chlieb", "rozok", "pecivo", "bageta", "donut", "taska", "croissant", "kolac", "vianock", "zavin "]),
    ("knedle", "Knedle a knedličky", ["knedl"]),
    ("kava", "Káva", ["kava", "kavy", "espresso", "jacobs", "tchibo", "nescafe", "capsul", "nespresso", "starbucks"]),
    ("caj", "Čaj", [" caj", "caje"]),
    ("pivo", "Pivo", ["pivo", "pivo ", "kozel", "budvar", "zlaty bazant", "corgon", "smadny mnich", "radler", "leziak"]),
    ("vino", "Víno", ["vino", "vina ", "prosecco", "sekt"]),
    ("destilaty", "Destiláty", ["vodka", "whisky", "whiskey", "rum ", "gin ", "borovicka", "liker", "koniak", "brandy", "destilat", "liehovin",
                                "vermut", "jagermeister", "becherovk"]),
    ("napoje", "Nápoje", ["cola", "pepsi", "fanta", "sprite", "dzus", "minerálna", "mineralna", "voda", "limonada", "napoj", "kofola",
                          "red bull", "sirup", "stava", "mattoni", "drink"]),
    ("cestoviny-a-ryza", "Cestoviny a ryža", ["cestoviny", "ryza", "spagety", "testoviny"]),
    ("olej", "Olej", ["olej", "olivovy"]),
    ("omacky", "Omáčky a dochucovadlá", ["kecup", "majonez", "tatarska omacka", "horcic", "bujon", "vegeta", "dochucovad", "dip "]),
    ("pracie-prostriedky", "Pracie prostriedky", ["prasok na pranie", "pracie", "ariel", "persil", "perwoll", "avivaz", "kapsule na pranie", "silan"]),
    ("cistiace-prostriedky", "Čistiace prostriedky", ["na riad", "umyvack", "somat", "cistiaci", "dezinfek", "wc cistic"]),
    ("toaletny-papier", "Toaletný papier", ["toaletny papier", "papierove utierky", "papierove vreckovky", "zewa", "vreckovk",
                                            "kuchynske utierky", "tento "]),
    ("kozmetika", "Kozmetika", ["sampon", "sprchovy", "krem", "zubna pasta", "dezodorant", "nivea", "dove", "gillette", "mydlo", "elmex",
                                "antiperspir", "lak na vlasy"]),
    ("pokrmy-pre-zvierata", "Krmivo pre zvieratá", ["krmivo", "granule", "pre psy", "pre macky", "whiskas", "pedigree", "felix "]),
    ("hracky", "Hračky", ["lego", "hracka", "plysov", "puzzle", "hra "]),
    ("kuchynske-potreby", "Kuchynské potreby", ["hrniec", "panvica", "wok", "plech", "forma na", "nuz", "pohar", "salka", "tanier", "pokrievk"]),
    ("kvety", "Kvety a rastliny", ["hviezda", "orchide", "kaktus", "kvet", "bonsaj", "kytica", "smrek"]),
]


NOT_FOOD = ("kavovar", "mlync", "varna kanvica", "hrnek", "sporak", "chladnicka", "pracka", "vysavac", "robot",
            # keyword traps seen in Billa/Terno/COOP leaflets: aftershave "voda", fish "v oleji", deli salads
            "po holeni", "lokse", " oleji", "lahodkovy salat", "ustna voda", "javorovy sirup", "sviecka", "kosicky na",
            "sportova taska", "zemiakove halusky", "zemiakove platky",
            # children's clothing with LEGO / FROZEN licences is not a toy
            "ponozk", "pyzam", "teplak", "tielk", "bielizen", "mikin", "tricko")


def classify(title: str) -> tuple[str, str] | None:
    t = " " + norm(title) + " "
    if any(b in t for b in NOT_FOOD):
        return None
    for slug, name, kws in TYPES:
        for k in kws:
            if " " + norm(k) + (" " if k.endswith(" ") else "") in t:    # trailing space in a keyword = whole word
                return slug, name
    return None
