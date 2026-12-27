"""Ryšio kabelių tinklo projektavimas: Primo ir Dijkstros algoritmai.

Grafas saugomas kaip žodynas:  grafas[u][v] = {"ilgis": metrai, "kaina": eurai}
Jungtis – surūšiuota pora (u, v), todėl (A, B) ir (B, A) yra ta pati jungtis.
"""
import heapq

# ---- KAINOS FORMULĖ --------------------
KAINA_UZ_M = {               # € už vieną trasos metrą pagal trasos tipą
    "lovelis": 1.65,         # esamas koridoriaus lovelis: kabelis 0,45 + klojimas 1,20
    "pertvara": 7.0,         # naujas kanalas ant sienos: kabelis, klojimas, kanalas ir jo montavimas
    "laikanti": 7.0,         # tas pats naujas kanalas
}
SIENOS_KAINA = {             # € už sienos kirtimą pagal trasos tipą
    "lovelis": 0.0,          # sienų gręžti nereikia
    "pertvara": 5.0,         # skylė paprastoje pertvaroje
    "laikanti": 60.0,        # deimantinis gręžimas per laikančiąją sieną
}
EPS = 1e-9                   # paklaida lyginant slankiojo kablelio skaičius


def kaina(ilgis, tipas):
    """Vienos jungties įrengimo kaina eurais."""
    return ilgis * KAINA_UZ_M[tipas] + SIENOS_KAINA[tipas]


def jungtis(u, v):
    """Vienodas jungties užrašas, nepriklausantis nuo krypties."""
    return (u, v) if u <= v else (v, u)


def sudaryti_grafa(objektai, jungtys):
    """Iš objektų ir jungčių sąrašo [u, v, ilgis, tipas] sudaro grafą."""
    grafas = {o: {} for o in objektai}
    for u, v, ilgis, tipas in jungtys:
        grafas[u][v] = grafas[v][u] = {"ilgis": ilgis, "kaina": kaina(ilgis, tipas)}
    return grafas


# ----  PRIMAS ---------------------------------------------------
def primas(grafas, pradzia, svoris="kaina"):
    """Minimalus jungiamasis medis. Grąžina jungčių aibę. Laikas O(E log E)."""
    prijungti = {pradzia}
    medis = set()
    eile = [(d[svoris], pradzia, v) for v, d in grafas[pradzia].items()]
    heapq.heapify(eile)
    while eile and len(prijungti) < len(grafas):
        _, u, v = heapq.heappop(eile)       # pigiausia jungtis iš medžio į išorę
        if v in prijungti:
            continue                        # abu galai jau medyje – praleidžiame
        prijungti.add(v)
        medis.add(jungtis(u, v))
        for t, d in grafas[v].items():
            if t not in prijungti:
                heapq.heappush(eile, (d[svoris], v, t))
    if len(prijungti) < len(grafas):
        raise ValueError("Tinklas nejungus: ne visus objektus įmanoma prijungti")
    return medis


# ----  DIJKSTRA -------------------------------------------------
def dijkstra(grafas, pradzia, svoris="ilgis"):
    """Trumpiausi keliai nuo pradžios. Grąžina (atstumai, ankstesnis). O(E log V)."""
    atstumai = {pradzia: 0.0}
    ankstesnis = {}
    eile = [(0.0, pradzia)]
    while eile:
        d, u = heapq.heappop(eile)          # artimiausias dar neapdorotas objektas
        if d > atstumai[u]:
            continue                        # pasenęs eilės įrašas
        for v, duom in grafas[u].items():
            naujas = d + duom[svoris]
            if naujas < atstumai.get(v, float("inf")):
                atstumai[v] = naujas
                ankstesnis[v] = u
                heapq.heappush(eile, (naujas, v))
    return atstumai, ankstesnis


def kelias(ankstesnis, tikslas):
    """Atkuria kelią [pradžia, ..., tikslas] iš Dijkstros rodyklių."""
    k = [tikslas]
    while k[-1] in ankstesnis:
        k.append(ankstesnis[k[-1]])
    return k[::-1]


# ---- PAGALBINĖS FUNKCIJOS ---------------------------------------------------
def pografis(grafas, jungtys):
    """Grafas, kuriame paliktos tik nurodytos jungtys (pvz., suprojektuotas tinklas)."""
    g = {u: {} for u in grafas}
    for u, v in jungtys:
        g[u][v] = g[v][u] = grafas[u][v]
    return g


def su_privalomomis(grafas, privalomos):
    """Kopija, kurioje privalomų jungčių kaina neigiama – Primas jas paims visada."""
    g = {u: dict(kaimynai) for u, kaimynai in grafas.items()}
    for u, v in privalomos:
        g[u][v] = g[v][u] = {"ilgis": grafas[u][v]["ilgis"], "kaina": -1.0}
    return g


def ivertinti(grafas, tinklas, centras, prioritetiniai, max_ilgis):
    """Tinklo rodikliai: bendra kaina ir maršrutai iki prioritetinių objektų."""
    ilgiai, rodykles = dijkstra(pografis(grafas, tinklas), centras)
    marsrutai = {
        p: {"ilgis": ilgiai[p], "kelias": kelias(rodykles, p),
            "tinka": ilgiai[p] <= max_ilgis + EPS}
        for p in prioritetiniai
    }
    return {
        "tinklas": tinklas,
        "kaina": sum(grafas[u][v]["kaina"] for u, v in tinklas),
        "marsrutai": marsrutai,
        "tenkina": all(m["tinka"] for m in marsrutai.values()),
    }


# ---- SPRENDIMAS: PRIMAS + DIJKSTRA ------------------------------------------
def projektuoti(grafas, centras, prioritetiniai, max_ilgis):
    """Pigiausias tinklas, kuriame prioritetinių objektų maršrutai neviršija ribos.

    1. Primas sudaro pigiausią medį.
    2. Dijkstra patikrina maršrutus iki prioritetinių objektų tame medyje.
    3. Jei maršrutas per ilgas – trumpiausio kelio jungtys tampa privalomos
       ir Primas kartojamas. Jei net trumpiausias kelias per ilgas – pažymima.
    """
    trumpiausi, rodykles = dijkstra(grafas, centras)     # trumpiausi įmanomi maršrutai
    privalomos, neimanomi = set(), set()
    for _ in range(len(prioritetiniai) + 1):
        tinklas = primas(su_privalomomis(grafas, privalomos), centras)
        ilgiai, _ = dijkstra(pografis(grafas, tinklas), centras)
        per_ilgi = [p for p in prioritetiniai
                    if ilgiai[p] > max_ilgis + EPS and p not in neimanomi]
        if not per_ilgi:
            break
        p = per_ilgi[0]
        if trumpiausi[p] > max_ilgis + EPS:
            neimanomi.add(p)                             # ribos įvykdyti neįmanoma
        else:
            k = kelias(rodykles, p)
            privalomos |= {jungtis(a, b) for a, b in zip(k, k[1:])}
    rezultatas = ivertinti(grafas, tinklas, centras, prioritetiniai, max_ilgis)
    rezultatas["privalomos"] = privalomos
    return rezultatas


# ---- BAZINIS METODAS PALYGINIMUI --------------------------------------------
def trumpiausiu_keliu_medis(grafas, centras):
    """Kiekvienas objektas jungiamas trumpiausiu keliu iki centro (Dijkstros medis)."""
    atstumai, rodykles = dijkstra(grafas, centras)
    if len(atstumai) < len(grafas):
        raise ValueError("Tinklas nejungus: ne visus objektus įmanoma prijungti")
    return {jungtis(v, u) for v, u in rodykles.items()}


# ---- GEDIMO ANALIZĖ ---------------------------------------------------------
def gedimas(grafas, sugedusi, centras, prioritetiniai, max_ilgis):
    """Perprojektuoja tinklą be sugedusios jungties. Grąžina None, jei alternatyvos nėra."""
    u, v = sugedusi
    if u not in grafas or v not in grafas[u]:
        raise ValueError(f"Tokios jungties nėra: {u} – {v}")
    be_jos = {a: {b: d for b, d in kaimynai.items() if jungtis(a, b) != jungtis(u, v)}
              for a, kaimynai in grafas.items()}
    try:
        return projektuoti(be_jos, centras, prioritetiniai, max_ilgis)
    except ValueError:
        return None                                      # jungtis buvo vienintelis kelias
