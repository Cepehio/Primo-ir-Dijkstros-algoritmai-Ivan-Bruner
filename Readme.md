# Gydymo įstaigos ryšio kabelių tinklo projektavimas

Pirmoji versija. Programa iš ryšio spintos nutiesia kabelius į visas gydymo įstaigos patalpas
kuo pigiau ir patikrina, ar trasos iki prioritetinių patalpų ne per ilgos.

| Algoritmas | Ką daro |
| --- | --- |
| **Primo** | Sudaro pigiausią tinklą, jungiantį visas patalpas (minimalų jungiamąjį medį) pagal kainą € |
| **Dijkstros** | Išmatuoja trasos ilgį metrais nuo spintos iki kiekvienos patalpos; palyginimui sudaro trumpiausių kelių medį |

Abu algoritmai parašyti patys (`tinklas.py`), naudojama tik standartinė Python biblioteka.

## Kas jau padaryta

- Pastato planas: 11 patalpų ir ryšio spinta, 20 galimų trasų (`duomenys/gydymo_istaiga.json`).
- Kainos formulė: `ilgis × kaina už metrą + sienos kirtimo kaina` (kol kas pirminiai įverčiai: 12 €/m; 0 / 30 / 250 €).
- Primo algoritmas randa pigiausią tinklą; Dijkstros – trasų ilgius ir trumpiausių kelių medį.
- Įvesties tikrinimas: trūkstami laukai, neigiami ilgiai, nežinomos patalpos, sugadintas failas.
- Testai: žinomi atsakymai, pilnas perrinkimas, Bellmanas-Fordas, ribiniai atvejai, klaidinga įvestis.

## Kas pastebėta

Pigiausias tinklas (1 074 €) iki registratūros P8 eina aplinkui – 37 m, o leidžiama 30 m.
Trumpiausių kelių medis ribą tenkina, bet kainuoja 1 560 €. Kitame žingsnyje reikia sujungti
abu algoritmus taip, kad tinklas liktų pigus, bet riba būtų tenkinama.

## Paleidimas

Reikia Python 3.9 ar naujesnės versijos, papildomų bibliotekų diegti nereikia.

```
python demo.py                           # pastato planas
python demo.py --max-ilgis 40            # kita riba
python demo.py --prioritetiniai P3 P11   # kitos prioritetinės patalpos
python demo.py kitas_failas.json         # kitas įvesties failas
```

Windows: jei `python` neveikia, rašykite `py`.

## Testavimas

```
python -m unittest -v
```

## Failai

| Failas | Kas jame |
| --- | --- |
| `tinklas.py` | Kainos formulė, Primo ir Dijkstros algoritmai, tinklo įvertinimas |
| `duomenys.py` | JSON nuskaitymas ir tikrinimas |
| `demo.py` | Paleidimas iš komandinės eilutės |
| `test_tinklas.py` | Testai |
| `duomenys/gydymo_istaiga.json` | Pastato planas |
| `Sprendimu_Zurnalas.md` | Kodėl pasirinkta taip, o ne kitaip |
