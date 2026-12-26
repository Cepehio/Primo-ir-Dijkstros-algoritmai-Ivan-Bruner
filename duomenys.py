"""Įvesties nuskaitymas ir tikrinimas."""
import json

from tinklas import SIENOS_KAINA


def _skaicius(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def patikrinti(d):
    """Patikrina įvesties žodyną. Radus klaidą meta ValueError su paaiškinimu."""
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
