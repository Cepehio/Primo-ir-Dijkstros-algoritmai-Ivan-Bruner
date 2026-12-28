"""Pagrindinis failas: kainos formulė, Primo ir Dijkstros algoritmai, projektavimas ir gedimo analizė.

Kas čia yra:
  kaina, sudaryti_grafa   – kainos formulė ir grafo sudarymas iš įvesties
  primas                  – Primo algoritmas: pigiausias jungiamasis medis
  dijkstra, kelias        – Dijkstros algoritmas: trumpiausi keliai ir kelio atkūrimas
  projektuoti             – sprendimas: Primas + Dijkstra (hibridas)
  trumpiausiu_keliu_medis – bazinis metodas palyginimui
  gedimas                 – tinklas be sugedusios jungties

Grafas saugomas kaip žodynas:  grafas[u][v] = {"ilgis": metrai, "kaina": eurai}.
Jungtis užrašoma surūšiuota pora (u, v), todėl (A, B) ir (B, A) yra ta pati jungtis.
"""
import heapq

# ---- KAINOS FORMULĖ ---------------------------------------------------------
# Kaina priklauso nuo trasos tipo: metro kaina ir vienkartinė sienos kirtimo kaina.
KAINA_UZ_M = {               # € už vieną trasos metrą
    "lovelis": 1.65,         # esamas koridoriaus lovelis: kabelis 0,45 + klojimas 1,20
    "pertvara": 7.0,         # naujas kanalas ant sienos: kabelis, klojimas, kanalas ir montavimas
    "laikanti": 7.0,         # tas pats naujas kanalas
}
SIENOS_KAINA = {             # € už sienos kirtimą
    "lovelis": 0.0,          # sienų gręžti nereikia
    "pertvara": 5.0,         # skylė paprastoje pertvaroje
    "laikanti": 60.0,        # deimantinis gręžimas per laikančiąją sieną
}
EPS = 1e-9                   # paklaida lyginant slankiojo kablelio skaičius


def kaina(ilgis, tipas):
    """Apskaičiuoja vienos jungties įrengimo kainą eurais."""
    return ilgis * KAINA_UZ_M[tipas] + SIENOS_KAINA[tipas]


def jungtis(u, v):
    """Grąžina vienodą jungties užrašą, nepriklausantį nuo krypties."""
    return (u, v) if u <= v else (v, u)


def sudaryti_grafa(objektai, jungtys):
    """Sudaro grafą iš objektų ir jungčių sąrašo [u, v, ilgis, tipas]."""
    grafas = {o: {} for o in objektai}
    for u, v, ilgis, tipas in jungtys:
        grafas[u][v] = grafas[v][u] = {"ilgis": ilgis, "kaina": kaina(ilgis, tipas)}
    return grafas


# ---- PRIMO ALGORITMAS -------------------------------------------------------
def primas(grafas, pradzia, svoris="kaina"):
    """Primo algoritmas. Sudaro minimalų jungiamąjį medį ir grąžina jo jungčių aibę.

    Medis auga nuo pradinio objekto: kiekviename žingsnyje prijungiama pigiausia
    jungtis, vedanti iš medžio į dar neprijungtą objektą. Pigiausią jungtį greitai
    randa krūva (heapq). Laikas O(E log E), atmintis O(V + E).
    """
    prijungti = {pradzia}
    medis = set()
    eile = [(d[svoris], pradzia, v) for v, d in grafas[pradzia].items()]
    heapq.heapify(eile)
    while eile and len(prijungti) < len(grafas):
        _, u, v = heapq.heappop(eile)       # pigiausia žinoma jungtis iš medžio į išorę
        if v in prijungti:
            continue                        # pasenęs įrašas: objektas jau prijungtas pigiau
        prijungti.add(v)
        medis.add(jungtis(u, v))
        for t, d in grafas[v].items():
            if t not in prijungti:
                heapq.heappush(eile, (d[svoris], v, t))   # naujo objekto jungtys tampa kandidatėmis
    if len(prijungti) < len(grafas):
        raise ValueError("Tinklas nejungus: ne visus objektus įmanoma prijungti")
    return medis


# ---- DIJKSTROS ALGORITMAS ---------------------------------------------------
def dijkstra(grafas, pradzia, svoris="ilgis"):
    """Dijkstros algoritmas. Grąžina (atstumai, ankstesnis) – trumpiausius kelius nuo pradžios.

    Kiekviename žingsnyje užbaigiamas arčiausias dar neužbaigtas objektas ir per jį
    tikrinama, ar kaimynus galima pasiekti trumpiau. Teisingas tik su neneigiamais
    svoriais. Laikas O(E log V), atmintis O(V + E).
    """
    atstumai = {pradzia: 0.0}
    ankstesnis = {}
    eile = [(0.0, pradzia)]
    while eile:
        d, u = heapq.heappop(eile)          # arčiausias dar neužbaigtas objektas
        if d > atstumai[u]:
            continue                        # pasenęs įrašas: objektas jau užbaigtas trumpiau
        for v, duom in grafas[u].items():
            naujas = d + duom[svoris]
            if naujas < atstumai.get(v, float("inf")):     # rastas trumpesnis kelias iki v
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
    """Grąžina grafą, kuriame paliktos tik nurodytos jungtys (pvz., suprojektuotas tinklas)."""
    g = {u: {} for u in grafas}
    for u, v in jungtys:
        g[u][v] = g[v][u] = grafas[u][v]
    return g


def su_privalomomis(grafas, privalomos):
    """Grąžina grafo kopiją, kurioje privalomų jungčių kaina yra −1, todėl Primas jas paima visada."""
    g = {u: dict(kaimynai) for u, kaimynai in grafas.items()}
    for u, v in privalomos:
        g[u][v] = g[v][u] = {"ilgis": grafas[u][v]["ilgis"], "kaina": -1.0}
    return g


def ivertinti(grafas, tinklas, centras, prioritetiniai, max_ilgis):
    """Apskaičiuoja tinklo rodiklius: bendrą kainą ir maršrutus iki prioritetinių objektų."""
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
    """Suprojektuoja pigiausią tinklą, kuriame prioritetinių objektų maršrutai neviršija ribos.

    1. Primas sudaro pigiausią medį.
    2. Dijkstra tame medyje patikrina maršrutus iki prioritetinių objektų.
    3. Jei maršrutas per ilgas, trumpiausio kelio jungtys tampa privalomos ir Primas
       kartojamas. Jei net trumpiausias kelias per ilgas, objektas pažymimas kaip neįmanomas.
    Rezultatas visada yra medis. Laikas O(P · E log E), P – prioritetinių objektų skaičius.
    """
    trumpiausi, rodykles = dijkstra(grafas, centras)     # trumpiausi įmanomi maršrutai visame grafe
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
    """Bazinis metodas: kiekvienas objektas jungiamas trumpiausiu keliu iki centro (Dijkstros medis)."""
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
        return None                                      # sugedusi jungtis buvo vienintelis kelias
