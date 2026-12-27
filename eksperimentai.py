"""Eksperimentas: laikas, atmintis ir sprendinio kokybė keliems problemos dydžiams.

Paleidimas:  python eksperimentai.py
Rezultatai:  rezultatai/eksperimentai.csv (visi matavimai),
             rezultatai/suvestine.csv (vidurkiai pagal dydį ir metodą) ir lentelė ekrane.
"""
import csv
import os
import sys
import time
import tracemalloc

from duomenys import generuoti
from tinklas import gedimas, ivertinti, primas, projektuoti, sudaryti_grafa, trumpiausiu_keliu_medis

# ---- EKSPERIMENTO KONFIGŪRACIJA ------------------------------
DYDZIAI = [100, 400, 1600, 6400]     # objektų skaičius
SEKLOS = [1, 2, 3, 4, 5]             # kiekvienam dydžiui – 5 skirtingi duomenų rinkiniai
KARTOJIMAI = 3                       # laikas matuojamas 3 kartus, imamas mažiausias
KATALOGAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rezultatai")


def matuoti(funkcija):
    """Grąžina (rezultatas, laikas ms, atminties pikas KB)."""
    laikai = []
    for _ in range(KARTOJIMAI):
        pradzia = time.perf_counter()
        rezultatas = funkcija()
        laikai.append((time.perf_counter() - pradzia) * 1000)
    tracemalloc.start()                  # atmintis matuojama atskirai, nes lėtina vykdymą
    funkcija()
    _, pikas = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return rezultatas, min(laikai), pikas / 1024


def vienas_bandymas(n, seed):
    """Visi metodai su tais pačiais duomenimis. Grąžina eilučių sąrašą CSV failui."""
    d = generuoti(n, seed)
    g = sudaryti_grafa(d["objektai"], d["jungtys"])
    c, prior, riba = d["centras"], d["prioritetiniai"], d["max_ilgis"]

    mst, t1, m1 = matuoti(lambda: primas(g, c))
    spt, t2, m2 = matuoti(lambda: trumpiausiu_keliu_medis(g, c))
    hib, t3, m3 = matuoti(lambda: projektuoti(g, c, prior, riba))
    sugedusi = tuple(hib["marsrutai"][prior[0]]["kelias"][:2])       # pirmoji prioritetinio maršruto jungtis
    alt, t4, m4 = matuoti(lambda: gedimas(g, sugedusi, c, prior, riba))

    variantai = [
        ("Primas (MST)", ivertinti(g, mst, c, prior, riba), t1, m1),
        ("Dijkstra (SPT, bazinis)", ivertinti(g, spt, c, prior, riba), t2, m2),
        ("Hibridas (Primas+Dijkstra)", hib, t3, m3),
        ("Hibridas po gedimo", alt, t4, m4),
    ]
    mst_kaina = variantai[0][1]["kaina"]
    eilutes = []
    for metodas, rez, laikas, atmintis in variantai:
        if rez is None:                                             # gedimui alternatyvos nėra
            continue
        ilgiausias = max(m["ilgis"] for m in rez["marsrutai"].values())
        eilutes.append({
            "n": n, "jungciu": len(d["jungtys"]), "seed": seed, "metodas": metodas,
            "laikas_ms": round(laikas, 3), "atmintis_kb": round(atmintis, 1),
            "kaina_eur": round(rez["kaina"], 2),
            "kaina_proc_nuo_mst": round(100 * rez["kaina"] / mst_kaina, 1),
            "ilgiausias_prior_marsrutas_m": round(ilgiausias, 1), "riba_m": riba,
            "tenkina_riba": int(rez["tenkina"]),
        })
    return eilutes


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(KATALOGAS, exist_ok=True)
    visos = []
    for n in DYDZIAI:
        for seed in SEKLOS:
            visos += vienas_bandymas(n, seed)
        print(f"n = {n}: atlikta")

    with open(os.path.join(KATALOGAS, "eksperimentai.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(visos[0]))
        w.writeheader()
        w.writerows(visos)

    suvestine = []
    for n in DYDZIAI:
        for metodas in dict.fromkeys(e["metodas"] for e in visos):
            grupe = [e for e in visos if e["n"] == n and e["metodas"] == metodas]
            if not grupe:
                continue
            vid = lambda laukas: sum(e[laukas] for e in grupe) / len(grupe)
            suvestine.append({
                "n": n, "jungciu_vid": round(vid("jungciu")), "metodas": metodas,
                "laikas_ms": round(vid("laikas_ms"), 2), "atmintis_kb": round(vid("atmintis_kb")),
                "kaina_proc_nuo_mst": round(vid("kaina_proc_nuo_mst"), 1),
                "marsrutas_proc_nuo_ribos": round(100 * sum(e["ilgiausias_prior_marsrutas_m"] / e["riba_m"] for e in grupe) / len(grupe)),
                "tenkina_riba": f"{sum(e['tenkina_riba'] for e in grupe)}/{len(grupe)}",
            })
    with open(os.path.join(KATALOGAS, "suvestine.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(suvestine[0]))
        w.writeheader()
        w.writerows(suvestine)

    print(f"\n{'n':>6}{'jungčių':>9}  {'metodas':<28}{'laikas ms':>10}{'atmintis KB':>13}"
          f"{'kaina % MST':>13}{'maršr. % ribos':>16}{'tenkina ribą':>14}")
    for s in suvestine:
        print(f"{s['n']:>6}{s['jungciu_vid']:>9}  {s['metodas']:<28}{s['laikas_ms']:>10.2f}{s['atmintis_kb']:>13}"
              f"{s['kaina_proc_nuo_mst']:>13.1f}{s['marsrutas_proc_nuo_ribos']:>16}{s['tenkina_riba']:>14}")
    print(f"\nRezultatai įrašyti į {KATALOGAS}")


if __name__ == "__main__":
    main()
