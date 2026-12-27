Programa iš ryšio spintos nutiesia kabelius į visas gydymo įstaigos patalpas
kuo pigiau, užtikrina, kad trasos iki prioritetinių patalpų neviršytų ribos, ir parodo, kas
nutinka nutrūkus jungčiai.

| Algoritmas | Ką daro |
| --- | --- |
**Primo** Sudaro pigiausią tinklą, jungiantį visas patalpas minimalų jungiamąjį medį pagal kainą €.
**Dijkstros** Išmatuoja trasos ilgį iki prioritetinių patalpų, jei per ilga randa trumpiausią kelią, kurio jungtys tampa privalomos. |

Abu algoritmai parašyti savarankiškai (`tinklas.py`), naudojama tik standartinė Python biblioteka.

## Kas naujo šioje versijoje

- **Hibridas** (`projektuoti`): jei pigiausiame tinkle trasa iki prioritetinės patalpos per ilga,
  trumpiausio kelio jungtys pažymimos privalomomis (laikina kaina −1) ir Primas paleidžiamas iš naujo.
  Rezultatas vėl yra medis. Pastatui: 1 136,80 € vietoj 1 074 €  abi ribos tenkinamos.
- **Keli prioritetiniai objektai**: po kiekvieno pakeitimo iš naujo tikrinami visi.
- **Gedimo analizė** (`gedimas`): jungtis pašalinama ir tinklas projektuojamas iš naujo, demonstracija
  rodo alternatyvą ir lentelę visoms jungtims.
- **Skaičių lyginimas su paklaida** (`EPS`): 7,5 + 3,3 + 14,9 kompiuteryje yra 25,700000000000003,
  todėl riba lyginama su paklaida 1e-9.
- Nauji testai: pastato projektas, savybė „MST kaina ≤ hibrido kaina ≤ trumpiausių kelių medžio kaina“,
  gedimas su alternatyva ir be jos, neįvykdoma riba, riba lygi maršrutui.

## Paleidimas

Reikia Python 3.9 ar naujesnės versijos, papildomų bibliotekų diegti nereikia.

```
python demo.py                           # pastato planas
python demo.py --max-ilgis 25            # griežtesnė riba
python demo.py --max-ilgis 20            # riba, kurios įvykdyti neįmanoma
python demo.py --gedimas P1 P4           # sugenda jungtis P1 – P4
python demo.py --prioritetiniai P3 P11   # kitos prioritetinės patalpos
python demo.py kitas_failas.json         # kitas įvesties failas
```

Windows: jei `python` neveikia, rašykite `py`.

## Testavimas

```
python -m unittest -v
```

## Kas dar liko

Kainos kol kas pirminiai įverčiai (12 €/m; 0 / 30 / 250 €) – reikia palyginti su kainoraščiais.
Dar nėra duomenų generatoriaus didesniems bandymams ir eksperimentų su keliais dydžiais.

## Failai

| Failas | Kas jame |
| --- | --- |
| `tinklas.py` | Kainos formulė, Primas, Dijkstra, hibridas, bazinis metodas, gedimas |
| `duomenys.py` | JSON nuskaitymas ir tikrinimas |
| `demo.py` | Paleidimas iš komandinės eilutės |
| `test_tinklas.py` | Testai |
| `duomenys/gydymo_istaiga.json` | Pastato planas |
| `Sprendimu_Zurnalas.md` | Kodėl padaryta taip |
