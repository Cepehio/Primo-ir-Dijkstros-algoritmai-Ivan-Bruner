"""Testai. Paleidimas:  python -m unittest -v

Kas čia yra:
  IprastiAtvejai   – žinomi atsakymai, palyginimas su pilnu perrinkimu ir Bellmanu-Fordu
  RibiniaiAtvejai  – vienas objektas, nejungus tinklas, gedimas be alternatyvos, neįvykdoma riba
  KlaidingaIvestis – trūkstami laukai, blogi skaičiai, nežinomi objektai, sugadintas failas
  Demonstracija    – demo.py paleidimas su failu, generatoriumi ir klaida
"""
import contextlib
import copy
import io
import itertools
import os
import tempfile
import unittest

import demo
from duomenys import generuoti, nuskaityti, patikrinti
from tinklas import (dijkstra, gedimas, ivertinti, kelias, pografis, primas, projektuoti,
                     sudaryti_grafa, trumpiausiu_keliu_medis)

PASTATAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "duomenys", "gydymo_istaiga.json")


def mazas_grafas():
    """Grąžina 5 objektų pavyzdį, kurio atsakymai suskaičiuoti ranka.

    Visos jungtys – „lovelis“, todėl kaina = 1,65 € x ilgis.
    Pigiausias medis: A–B (2), B–C (2), C–D (2), D–E (3) -> ilgis 9, kaina 14,85 €.
    Trumpiausi keliai nuo A: B = 2, C = 3, D = 5, E = 8 (A -> C -> D -> E).
    Medžiai skiriasi: Primas ima B–C, o trumpiausias kelias iki C eina tiesiai A–C.
    """
    jungtys = [["A", "B", 2, "lovelis"], ["A", "C", 3, "lovelis"], ["B", "C", 2, "lovelis"],
               ["C", "D", 2, "lovelis"], ["B", "D", 5, "lovelis"], ["D", "E", 3, "lovelis"],
               ["C", "E", 6, "lovelis"]]
    return sudaryti_grafa("ABCDE", jungtys)


def kaina(grafas, jungtys):
    return sum(grafas[u][v]["kaina"] for u, v in jungtys)


def ar_jungiamasis_medis(grafas, jungtys):
    pasiekiami, _ = dijkstra(pografis(grafas, jungtys), next(iter(grafas)))
    return len(jungtys) == len(grafas) - 1 and len(pasiekiami) == len(grafas)


def pigiausias_perrinkimu(grafas):
    """Patikros metodas Primui: perrenka visus jungčių rinkinius ir randa pigiausią medį."""
    visos = sorted({tuple(sorted((u, v))) for u in grafas for v in grafas[u]})
    return min(kaina(grafas, rinkinys)
               for rinkinys in itertools.combinations(visos, len(grafas) - 1)
               if ar_jungiamasis_medis(grafas, rinkinys))


def bellmanas_fordas(grafas, pradzia):
    """Patikros metodas Dijkstrai: Bellmanas-Fordas – lėtas, bet paprastas trumpiausių kelių algoritmas."""
    atst = {u: float("inf") for u in grafas}
    atst[pradzia] = 0.0
    for _ in range(len(grafas) - 1):
        for u in grafas:
            for v, d in grafas[u].items():
                atst[v] = min(atst[v], atst[u] + d["ilgis"])
    return atst


class IprastiAtvejai(unittest.TestCase):
    def test_primas_zinomas_atsakymas(self):
        g = mazas_grafas()
        medis = primas(g, "A")
        self.assertEqual(medis, {("A", "B"), ("B", "C"), ("C", "D"), ("D", "E")})
        self.assertAlmostEqual(kaina(g, medis), 14.85)

    def test_primas_nepriklauso_nuo_pradzios(self):
        g = mazas_grafas()
        self.assertEqual(primas(g, "A"), primas(g, "E"))

    def test_dijkstra_zinomas_atsakymas(self):
        atst, rod = dijkstra(mazas_grafas(), "A")
        self.assertEqual(atst, {"A": 0.0, "B": 2.0, "C": 3.0, "D": 5.0, "E": 8.0})
        self.assertEqual(kelias(rod, "E"), ["A", "C", "D", "E"])

    def test_primas_sutampa_su_pilnu_perrinkimu(self):
        for seed in range(1, 6):
            d = generuoti(8, seed)
            g = sudaryti_grafa(d["objektai"], d["jungtys"])
            self.assertAlmostEqual(kaina(g, primas(g, "Spinta")), pigiausias_perrinkimu(g))

    def test_dijkstra_sutampa_su_bellmanu_fordu(self):
        for seed in range(1, 6):
            d = generuoti(40, seed)
            g = sudaryti_grafa(d["objektai"], d["jungtys"])
            atst, _ = dijkstra(g, "Spinta")
            laukiama = bellmanas_fordas(g, "Spinta")
            for u in g:
                self.assertAlmostEqual(atst[u], laukiama[u])

    def test_pastato_projektas(self):
        d = nuskaityti(PASTATAS)
        g = sudaryti_grafa(d["objektai"], d["jungtys"])
        mst = ivertinti(g, primas(g, "Spinta"), "Spinta", ["P1", "P8"], 30)
        self.assertAlmostEqual(mst["kaina"], 181.88)
        self.assertAlmostEqual(mst["marsrutai"]["P8"]["ilgis"], 49.8)      # per ilgas
        self.assertFalse(mst["tenkina"])
        rez = projektuoti(g, "Spinta", ["P1", "P8"], 30)
        self.assertAlmostEqual(rez["kaina"], 248.24)
        self.assertEqual(rez["privalomos"], {("P8", "Spinta")})
        self.assertAlmostEqual(rez["marsrutai"]["P8"]["ilgis"], 6.0)
        self.assertAlmostEqual(rez["marsrutai"]["P1"]["ilgis"], 25.9)
        self.assertTrue(rez["tenkina"])

    def test_hibridas_tarp_mst_ir_spt(self):
        """Savybė: MST kaina <= hibrido kaina <= SPT kaina, hibridas tenkina ribą, kai tai įmanoma."""
        for seed in range(1, 11):
            d = generuoti(60, seed)
            g = sudaryti_grafa(d["objektai"], d["jungtys"])
            c, prior, riba = d["centras"], d["prioritetiniai"], d["max_ilgis"]
            rez = projektuoti(g, c, prior, riba)
            self.assertTrue(ar_jungiamasis_medis(g, rez["tinklas"]))
            self.assertLessEqual(kaina(g, primas(g, c)), rez["kaina"] + 1e-6)
            self.assertLessEqual(rez["kaina"], kaina(g, trumpiausiu_keliu_medis(g, c)) + 1e-6)
            trumpiausi, _ = dijkstra(g, c)
            if all(trumpiausi[p] <= riba for p in prior):
                self.assertTrue(rez["tenkina"])

    def test_gedimas_turi_alternatyva(self):
        d = nuskaityti(PASTATAS)
        g = sudaryti_grafa(d["objektai"], d["jungtys"])
        alt = gedimas(g, ("Spinta", "P8"), "Spinta", ["P1", "P8"], 30)
        self.assertNotIn(("P8", "Spinta"), alt["tinklas"])
        self.assertAlmostEqual(alt["marsrutai"]["P8"]["ilgis"], 12.6)       # Spinta -> P6 -> P7 -> P8
        self.assertTrue(alt["tenkina"])

    def test_generatorius_atkuriamas(self):
        self.assertEqual(generuoti(50, 3), generuoti(50, 3))
        self.assertNotEqual(generuoti(50, 3), generuoti(50, 4))


class RibiniaiAtvejai(unittest.TestCase):
    def test_vienas_objektas(self):
        g = sudaryti_grafa({"A": [0, 0]}, [])
        rez = projektuoti(g, "A", [], 10)
        self.assertEqual(rez["tinklas"], set())
        self.assertEqual(rez["kaina"], 0)

    def test_prioritetinis_objektas_yra_centras(self):
        rez = projektuoti(mazas_grafas(), "A", ["A"], 1)
        self.assertEqual(rez["marsrutai"]["A"]["ilgis"], 0.0)
        self.assertTrue(rez["tenkina"])

    def test_nejungus_tinklas(self):
        g = sudaryti_grafa("ABC", [["A", "B", 1, "lovelis"]])               # C niekur neprijungtas
        with self.assertRaises(ValueError):
            primas(g, "A")
        with self.assertRaises(ValueError):
            trumpiausiu_keliu_medis(g, "A")
        with self.assertRaises(ValueError):
            projektuoti(g, "A", ["B"], 10)

    def test_gedimas_be_alternatyvos(self):
        g = sudaryti_grafa("ABC", [["A", "B", 1, "lovelis"], ["B", "C", 1, "lovelis"]])
        self.assertIsNone(gedimas(g, ("A", "B"), "A", ["C"], 10))            # A–B yra vienintelis kelias

    def test_ribos_ivykdyti_neimanoma(self):
        rez = projektuoti(mazas_grafas(), "A", ["E"], 5)                     # trumpiausias kelias iki E yra 8
        self.assertFalse(rez["tenkina"])
        self.assertFalse(rez["marsrutai"]["E"]["tinka"])
        self.assertTrue(ar_jungiamasis_medis(mazas_grafas(), rez["tinklas"]))   # tinklas vis tiek sudarytas

    def test_riba_lygiai_lygi_marsrutui(self):
        d = nuskaityti(PASTATAS)
        g = sudaryti_grafa(d["objektai"], d["jungtys"])
        rez = projektuoti(g, "Spinta", ["P9"], 24.9)
        self.assertEqual(rez["privalomos"], set())
        self.assertTrue(rez["tenkina"])

    def test_antras_prioritetinis_nesugadina_pirmo(self):
        d = nuskaityti(PASTATAS)
        g = sudaryti_grafa(d["objektai"], d["jungtys"])
        rez = projektuoti(g, "Spinta", ["P1", "P8"], 25)                     # abiem reikia privalomų jungčių
        self.assertTrue(rez["tenkina"])
        self.assertAlmostEqual(rez["marsrutai"]["P1"]["ilgis"], 22.7)


class KlaidingaIvestis(unittest.TestCase):
    def setUp(self):
        self.d = {"centras": "A", "prioritetiniai": ["B"], "max_ilgis": 10,
                  "objektai": {"A": [0, 0], "B": [1, 0]}, "jungtys": [["A", "B", 1, "lovelis"]]}

    def blogas(self, **pakeitimai):
        d = copy.deepcopy(self.d)
        d.update(pakeitimai)
        with self.assertRaises(ValueError):
            patikrinti(d)

    def test_teisinga_ivestis_priimama(self):
        self.assertIs(patikrinti(self.d), self.d)

    def test_neigiamas_ir_nulinis_ilgis(self):
        self.blogas(jungtys=[["A", "B", -1, "lovelis"]])
        self.blogas(jungtys=[["A", "B", 0, "lovelis"]])
        self.blogas(jungtys=[["A", "B", "ilgas", "lovelis"]])

    def test_nezinomas_objektas_ar_tipas(self):
        self.blogas(jungtys=[["A", "X", 1, "lovelis"]])
        self.blogas(jungtys=[["A", "B", 1, "tunelis"]])
        self.blogas(centras="X")
        self.blogas(prioritetiniai=["X"])

    def test_bloga_struktura(self):
        self.blogas(jungtys=[["A", "B", 1]])                                # trūksta tipo
        self.blogas(jungtys=[["A", "A", 1, "lovelis"]])                     # jungtis su savimi
        self.blogas(jungtys=[["A", "B", 1, "lovelis"], ["B", "A", 2, "lovelis"]])   # pakartota
        self.blogas(objektai={})
        self.blogas(objektai={"A": [0], "B": [1, 0]})
        self.blogas(max_ilgis=0)
        self.blogas(max_ilgis="daug")
        with self.assertRaises(ValueError):
            patikrinti({"centras": "A"})                                    # trūksta laukų
        with self.assertRaises(ValueError):
            patikrinti([1, 2, 3])

    def test_blogas_failas(self):
        with self.assertRaises(ValueError):
            nuskaityti("tokio_failo_nera.json")
        with tempfile.TemporaryDirectory() as katalogas:
            kelias_iki = os.path.join(katalogas, "blogas.json")
            with open(kelias_iki, "w", encoding="utf-8") as f:
                f.write("{ tai ne JSON")
            with self.assertRaises(ValueError):
                nuskaityti(kelias_iki)

    def test_blogi_parametrai(self):
        with self.assertRaises(ValueError):
            generuoti(2)
        with self.assertRaises(ValueError):
            generuoti("daug")
        with self.assertRaises(ValueError):
            gedimas(mazas_grafas(), ("A", "E"), "A", [], 10)                # tokios jungties nėra


class Demonstracija(unittest.TestCase):
    def paleisti(self, *argumentai):
        with tempfile.TemporaryDirectory() as katalogas:
            brezinys = os.path.join(katalogas, "t.svg")
            isvestis = io.StringIO()
            with contextlib.redirect_stdout(isvestis):
                kodas = demo.main([*argumentai, "--brezinys", brezinys])
            return kodas, isvestis.getvalue(), os.path.exists(brezinys)

    def test_demo_veikia(self):
        kodas, tekstas, yra_brezinys = self.paleisti(PASTATAS)
        self.assertEqual(kodas, 0)
        self.assertIn("248.24", tekstas)
        self.assertTrue(yra_brezinys)

    def test_demo_su_generatoriumi(self):
        kodas, _, _ = self.paleisti("--generuoti", "30", "--seed", "2")
        self.assertEqual(kodas, 0)

    def test_demo_pranesa_klaida(self):
        kodas, tekstas, _ = self.paleisti("tokio_failo_nera.json")
        self.assertEqual(kodas, 1)
        self.assertIn("Klaida", tekstas)


if __name__ == "__main__":
    unittest.main()
