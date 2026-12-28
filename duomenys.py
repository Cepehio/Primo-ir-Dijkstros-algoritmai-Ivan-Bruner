"""Įvesties failas: nuskaitymas, tikrinimas ir sintetinių duomenų generatorius.

Kas čia yra:
  patikrinti  – tikrina įvesties žodyną ir meta ValueError su paaiškinimu
  nuskaityti  – nuskaito JSON failą ir jį patikrina
  generuoti   – sukuria sintetinį pastatą iš n objektų su fiksuota sėkla
"""
import json
import math
import random

from tinklas import SIENOS_KAINA


def _skaicius(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def patikrinti(d):
    """Tikrina įvesties žodyną: laukus, koordinates, jungtis, tipus. Radus klaidą meta ValueError."""
    if not isinstance(d, dict):
        raise ValueError("Įvestis turi būti JSON objektas")
    for raktas in ("objektai", "jungtys", "centras", "prioritetiniai", "max_ilgis"):
        if raktas not in d:
            raise ValueError(f"Trūksta lauko: {raktas}")
    objektai = d["objektai"]
    if not isinstance(objektai, dict) or not objektai:
        raise ValueError("Laukas 'objektai' turi būti netuščias žodynas")
    for vardas, xy in objektai.items():
        if not (isinstance(xy, list) and len(xy) == 2 and all(_skaicius(c) for c in xy)):
            raise ValueError(f"Objekto {vardas} koordinatės turi būti [x, y]")
    if d["centras"] not in objektai:
        raise ValueError(f"Nežinomas centras: {d['centras']}")
    if not isinstance(d["prioritetiniai"], list):
        raise ValueError("Laukas 'prioritetiniai' turi būti sąrašas")
    for p in d["prioritetiniai"]:
        if p not in objektai:
            raise ValueError(f"Nežinomas prioritetinis objektas: {p}")
    if not _skaicius(d["max_ilgis"]) or d["max_ilgis"] <= 0:
        raise ValueError("Laukas 'max_ilgis' turi būti teigiamas skaičius")
    if not isinstance(d["jungtys"], list):
        raise ValueError("Laukas 'jungtys' turi būti sąrašas")
    matytos = set()
    for j in d["jungtys"]:
        if not (isinstance(j, list) and len(j) == 4):
            raise ValueError(f"Jungtis turi būti [objektas, objektas, ilgis, tipas]: {j}")
        u, v, ilgis, tipas = j
        if u not in objektai or v not in objektai:
            raise ValueError(f"Jungtis su nežinomu objektu: {u} – {v}")
        if u == v:
            raise ValueError(f"Jungtis negali jungti objekto su savimi: {u}")
        if not _skaicius(ilgis) or ilgis <= 0:
            raise ValueError(f"Jungties {u} – {v} ilgis turi būti teigiamas skaičius")
        if tipas not in SIENOS_KAINA:
            raise ValueError(f"Nežinomas jungties tipas '{tipas}'. Galimi: {', '.join(SIENOS_KAINA)}")
        if frozenset((u, v)) in matytos:
            raise ValueError(f"Jungtis pakartota: {u} – {v}")
        matytos.add(frozenset((u, v)))
    return d


def nuskaityti(failas):
    """Nuskaito ir patikrina JSON įvesties failą."""
    try:
        with open(failas, encoding="utf-8") as f:
            return patikrinti(json.load(f))
    except FileNotFoundError:
        raise ValueError(f"Failas nerastas: {failas}")
    except json.JSONDecodeError as e:
        raise ValueError(f"Blogas JSON formatas: {e}")


def generuoti(n, seed=1):
    """Generuoja sintetinį pastatą iš n objektų. Ta pati sėkla visada duoda tuos pačius duomenis.

    Objektai išdėstomi eilėmis kas 5 m su atsitiktiniu poslinkiu iki 2 m.
    Kiekvienas jungiamas su kaimynu dešinėje ir apačioje, kartais – įstrižai, todėl
    grafas visada jungus ir generavimas trunka O(n).
    Ilgis skaičiuojamas stačiais kampais, nes kabelis klojamas palei sienas.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 3:
        raise ValueError("Objektų skaičius turi būti sveikasis skaičius, ne mažesnis už 3")
    rnd = random.Random(seed)
    stulp = math.ceil(math.sqrt(n))
    vardai = [f"P{i}" for i in range(n)]
    vardai[n // 2] = "Spinta"
    objektai = {
        v: [round(i % stulp * 5 + rnd.uniform(0, 2), 1), round(i // stulp * 5 + rnd.uniform(0, 2), 1)]
        for i, v in enumerate(vardai)
    }

    def atstumas(a, b):
        (x1, y1), (x2, y2) = objektai[a], objektai[b]
        return round(abs(x1 - x2) + abs(y1 - y2), 1)

    jungtys = []

    def prideti(i, j):
        tipas = rnd.choices(["lovelis", "pertvara", "laikanti"], [5, 3, 2])[0]
        jungtys.append([vardai[i], vardai[j], max(atstumas(vardai[i], vardai[j]), 0.1), tipas])

    for i in range(n):
        yra_desinej = (i + 1) % stulp != 0 and i + 1 < n
        if yra_desinej:
            prideti(i, i + 1)
        if i + stulp < n:
            prideti(i, i + stulp)
        if yra_desinej and i + stulp + 1 < n and rnd.random() < 0.3:
            prideti(i, i + stulp + 1)

    prioritetiniai = rnd.sample([v for v in vardai if v != "Spinta"], 2)
    toliausias = max(atstumas("Spinta", p) for p in prioritetiniai)
    return patikrinti({
        "aprasymas": f"Sintetiniai duomenys: n={n}, seed={seed}",
        "centras": "Spinta",
        "prioritetiniai": prioritetiniai,
        "max_ilgis": round(1.5 * toliausias, 1),     # riba: 1,5 karto tiesioginis atstumas iki tolimesnio prioritetinio
        "objektai": objektai,
        "jungtys": jungtys,
    })
