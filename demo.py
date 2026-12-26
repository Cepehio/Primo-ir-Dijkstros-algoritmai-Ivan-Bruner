"""
Programa nuskaito pastato planą, Primo algoritmu sudaro pigiausią tinklą, Dijkstros
algoritmu išmatuoja maršrutus iki prioritetinių patalpų ir palygina su trumpiausių
kelių medžiu (bazinis metodas). Parametrai: --max-ilgis, --prioritetiniai, failas.
"""
import argparse
import os
import sys

from duomenys import nuskaityti, patikrinti
from tinklas import ivertinti, primas, sudaryti_grafa, trumpiausiu_keliu_medis

NUMATYTAS_FAILAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duomenys", "gydymo_istaiga.json")


def spausdinti_tinkla(grafas, rez):
    for u, v in sorted(rez["tinklas"]):
        d = grafas[u][v]
        print(f"  {u + ' – ' + v:<16}{d['ilgis']:>7.1f} m{d['kaina']:>10.2f} €")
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
    a = ap.parse_args(argv)

    try:
        d = nuskaityti(a.failas)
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

        mst = ivertinti(grafas, primas(grafas, centras), centras, prior, riba)
        print("\n=== PIGIAUSIAS TINKLAS (Primas) ===")
        spausdinti_tinkla(grafas, mst)
        spausdinti_marsrutus(mst, riba)

        spt = ivertinti(grafas, trumpiausiu_keliu_medis(grafas, centras), centras, prior, riba)
        print("\n=== PALYGINIMAS (tie patys duomenys) ===")
        print(f"  {'Metodas':<28}{'Kaina €':>10}" + "".join(f"{p + ' m':>10}" for p in prior) + "   Riba")
        for vardas, rez in (("Primas (MST)", mst), ("Dijkstra (SPT, bazinis)", spt)):
            eilute = f"  {vardas:<28}{rez['kaina']:>10.2f}"
            eilute += "".join(f"{rez['marsrutai'][p]['ilgis']:>10.1f}" for p in prior)
            print(eilute + ("   tenkinama" if rez["tenkina"] else "   NETENKINAMA"))
        if not mst["tenkina"] and spt["tenkina"]:
            print("  Pigiausias tinklas ribos netenkina, trumpiausių kelių medis – tenkina, bet brangiau.")
    except ValueError as e:
        print(f"Klaida: {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
