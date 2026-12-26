"""Ryšio kabelių tinklo projektavimas: Primo ir Dijkstros algoritmai.

Grafas saugomas kaip žodynas:  grafas[u][v] = {"ilgis": metrai, "kaina": eurai}
Jungtis – surūšiuota pora (u, v), todėl (A, B) ir (B, A) yra ta pati jungtis.
"""
import heapq

# ---- KAINOS FORMULĖ --------------------
KAINA_UZ_M = {               # € už vieną trasos metrą (pirminis įvertis, tikslintinas pagal kainoraščius)
    "lovelis": 12.0,
    "pertvara": 12.0,
    "laikanti": 12.0,
}
SIENOS_KAINA = {             # € už sienos kirtimą (pirminis įvertis)
    "lovelis": 0.0,          # sienų gręžti nereikia
    "pertvara": 30.0,        # skylė paprastoje pertvaroje
    "laikanti": 250.0,       # gręžimas per laikančiąją sieną
}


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




def ivertinti(grafas, tinklas, centras, prioritetiniai, max_ilgis):
    """Tinklo rodikliai: bendra kaina ir maršrutai iki prioritetinių objektų."""
    ilgiai, rodykles = dijkstra(pografis(grafas, tinklas), centras)
    marsrutai = {
        p: {"ilgis": ilgiai[p], "kelias": kelias(rodykles, p),
            "tinka": ilgiai[p] <= max_ilgis }
        for p in prioritetiniai
    }
    return {
        "tinklas": tinklas,
        "kaina": sum(grafas[u][v]["kaina"] for u, v in tinklas),
        "marsrutai": marsrutai,
        "tenkina": all(m["tinka"] for m in marsrutai.values()),
    }


# ---- BAZINIS METODAS PALYGINIMUI --------------------------------------------
def trumpiausiu_keliu_medis(grafas, centras):
    """Kiekvienas objektas jungiamas trumpiausiu keliu iki centro (Dijkstros medis)."""
    atstumai, rodykles = dijkstra(grafas, centras)
    if len(atstumai) < len(grafas):
        raise ValueError("Tinklas nejungus: ne visus objektus įmanoma prijungti")
    return {jungtis(v, u) for v, u in rodykles.items()}
