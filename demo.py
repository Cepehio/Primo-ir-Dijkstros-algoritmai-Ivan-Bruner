"""
Programa nuskaito arba sugeneruoja duomenis, suprojektuoja tinklą (Primas + Dijkstra),
palygina tris metodus, parodo gedimo alternatyvą, atsparumo lentelę ir įrašo SVG brėžinį.
Parametrai keičiami be kodo keitimo: --max-ilgis, --prioritetiniai, --gedimas, --generuoti, --seed.
"""
import argparse
import os
import sys

from duomenys import generuoti, nuskaityti, patikrinti
from piesinys import piesti
from tinklas import gedimas, ivertinti, primas, projektuoti, sudaryti_grafa, trumpiausiu_keliu_medis

NUMATYTAS_FAILAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duomenys", "gydymo_istaiga.json")
NUMATYTAS_BREZINYS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rezultatai", "tinklas.svg")


def spausdinti_tinkla(grafas, rez):
    for u, v in sorted(rez["tinklas"]):
        d = grafas[u][v]
        zyma = "  <- privaloma dėl prioritetinio maršruto" if (u, v) in rez.get("privalomos", ()) else ""
        print(f"  {u + ' – ' + v:<16}{d['ilgis']:>7.1f} m{d['kaina']:>10.2f} €{zyma}")
    print(f"  Bendra kaina: {rez['kaina']:.2f} €")


def spausdinti_marsrutus(rez, max_ilgis):
    for p, m in rez["marsrutai"].items():
        busena = "TINKA" if m["tinka"] else "PER ILGAS"
        print(f"  {p}: {m['ilgis']:.1f} m (riba {max_ilgis:g} m) {busena}:  {' -> '.join(m['kelias'])}")


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")       # lietuviškos raidės Windows konsolėje
    ap = argparse.ArgumentParser(description="Ryšio kabelių tinklo projektavimas (Primas + Dijkstra)")
    ap.add_argument("failas", nargs="?", default=NUMATYTAS_FAILAS, help="JSON įvesties failas")
    ap.add_argument("--max-ilgis", type=float, help="pakeisti prioritetinio maršruto ribą (m)")
    ap.add_argument("--prioritetiniai", nargs="+", help="pakeisti prioritetinių objektų sąrašą")
    ap.add_argument("--gedimas", nargs=2, metavar=("A", "B"), help="sugedusi jungtis A – B")
    ap.add_argument("--generuoti", type=int, metavar="N", help="vietoj failo sugeneruoti N objektų")
    ap.add_argument("--seed", type=int, default=1, help="generatoriaus sėkla (numatyta 1)")
    ap.add_argument("--brezinys", default=NUMATYTAS_BREZINYS, help="kur įrašyti SVG brėžinį")
    ap.add_argument("--atsparumas", action="store_true",
                    help="visų jungčių gedimų lentelė ir dideliems tinklams (numatyta – tik iki 100 jungčių)")
    a = ap.parse_args(argv)

    try:
        d = generuoti(a.generuoti, a.seed) if a.generuoti is not None else nuskaityti(a.failas)
        if a.max_ilgis is not None:
            d["max_ilgis"] = a.max_ilgis
        if a.prioritetiniai:
            d["prioritetiniai"] = a.prioritetiniai
        patikrinti(d)
        grafas = sudaryti_grafa(d["objektai"], d["jungtys"])
        centras, prior, riba = d["centras"], d["prioritetiniai"], d["max_ilgis"]

        print("=== DUOMENYS ===")
        print(f"  Objektų: {len(grafas)}, galimų jungčių: {len(d['jungtys'])}, centras: {centras}")
        print(f"  Prioritetiniai: {', '.join(prior) or '-'}; didžiausias maršruto ilgis: {riba:g} m")

        rez = projektuoti(grafas, centras, prior, riba)
        print("\n=== SUPROJEKTUOTAS TINKLAS (Primas + Dijkstra) ===")
        spausdinti_tinkla(grafas, rez)
        spausdinti_marsrutus(rez, riba)
        if not rez["tenkina"]:
            print("  DĖMESIO: ribos įvykdyti neįmanoma – net trumpiausias galimas kelias per ilgas.")

        print("\n=== PALYGINIMAS (tie patys duomenys) ===")
        variantai = [
            ("Primas (MST)", ivertinti(grafas, primas(grafas, centras), centras, prior, riba)),
            ("Dijkstra (SPT, bazinis)", ivertinti(grafas, trumpiausiu_keliu_medis(grafas, centras), centras, prior, riba)),
            ("Hibridas (Primas+Dijkstra)", rez),
        ]
        print(f"  {'Metodas':<28}{'Kaina €':>10}" + "".join(f"{p + ' m':>10}" for p in prior) + "   Riba")
        for vardas, r in variantai:
            ilgiai = "".join(f"{r['marsrutai'][p]['ilgis']:>10.1f}" for p in prior)
            print(f"  {vardas:<28}{r['kaina']:>10.2f}{ilgiai}   {'tenkinama' if r['tenkina'] else 'NETENKINAMA'}")

        sugedusi = alt = None
        if rez["tinklas"]:
            if a.gedimas:
                sugedusi = tuple(a.gedimas)
            elif prior and len(rez["marsrutai"][prior[0]]["kelias"]) > 1:
                sugedusi = tuple(rez["marsrutai"][prior[0]]["kelias"][:2])   # numatytas gedimas: pirmoji prioritetinio maršruto jungtis
            else:
                sugedusi = sorted(rez["tinklas"])[0]
            print(f"\n=== GEDIMAS: {sugedusi[0]} – {sugedusi[1]} ===")
            alt = gedimas(grafas, sugedusi, centras, prior, riba)
            if alt is None:
                print("  Alternatyvos nėra: be šios jungties dalis objektų lieka atkirsti.")
            else:
                naujos = sorted(alt["tinklas"] - rez["tinklas"])
                print(f"  Alternatyva yra. Nauja kaina: {alt['kaina']:.2f} € ({alt['kaina'] - rez['kaina']:+.2f} €)")
                print("  Papildomai įrengti: " + (", ".join(f"{u} – {v}" for u, v in naujos) or "nieko (jungtis nebuvo naudojama)"))
                spausdinti_marsrutus(alt, riba)

            print("\n=== ATSPARUMAS: kas būtų sugedus kiekvienai tinklo jungčiai ===")
            if len(rez["tinklas"]) > 100 and not a.atsparumas:
                # kiekvienai jungčiai kartojamas visas projektavimas, todėl laikas O(V · P · E log E)
                print(f"  Praleista: {len(rez['tinklas'])} jungčių, kiekvienai perprojektuojamas visas tinklas. "
                      "Paleiskite su --atsparumas, jei norite laukti.")
            else:
                print(f"  {'Jungtis':<16}{'Alternatyva':<13}{'Kainos pokytis €':>17}   Riba")
            for u, v in (sorted(rez["tinklas"]) if len(rez["tinklas"]) <= 100 or a.atsparumas else []):
                alt2 = gedimas(grafas, (u, v), centras, prior, riba)
                if alt2 is None:
                    print(f"  {u + ' – ' + v:<16}{'NĖRA':<13}")
                else:
                    print(f"  {u + ' – ' + v:<16}{'yra':<13}{alt2['kaina'] - rez['kaina']:>+17.2f}   "
                          f"{'tenkinama' if alt2['tenkina'] else 'NETENKINAMA'}")

        os.makedirs(os.path.dirname(os.path.abspath(a.brezinys)), exist_ok=True)
        piesti(a.brezinys, d["objektai"], grafas, rez["tinklas"], centras, prior, rez["privalomos"])
        print(f"\nBrėžinys įrašytas: {a.brezinys}")
        if alt is not None:
            po_gedimo = a.brezinys.replace(".svg", "_po_gedimo.svg")
            piesti(po_gedimo, d["objektai"], grafas, alt["tinklas"], centras, prior, alt["privalomos"], sugedusi)
            print(f"Brėžinys po gedimo: {po_gedimo}")
        return 0
    except ValueError as klaida:
        print(f"Klaida: {klaida}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
