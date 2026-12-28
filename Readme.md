
Programa suprojektuoja pigiausią kabelių trasų tinklą, kuris sujungia ryšio spintą su visomis
patalpomis, patikrina trasos ilgį iki prioritetinių patalpų ir parodo alternatyvą sugedus jungčiai.

 Algoritmas

 **Primo** Sudaro pigiausią jungiamąjį medį (bazinį tinklą) pagal kainą €.  
**Dijkstros**  Skaičiuoja trasos ilgį iki prioritetinių patalpų, jei per ilga – suranda trumpiausią kelią, kurio jungtys tampa privalomos 

Abu algoritmai parašyti patys (`tinklas.py`), naudojama tik standartinė Python biblioteka.

## 1. Aplinkos paruošimas

- Reikia **Python 3.9 ar naujesnės** versijos (kurta ir tikrinta su Python 3.13).

## 2. Paleidimas

```
python demo.py
```

Programa išspausdina suprojektuotą tinklą, jo kainą, maršrutus iki prioritetinių patalpų,
trijų metodų palyginimą, gedimo alternatyvą ir įrašo brėžinius `rezultatai/tinklas.svg` bei
`rezultatai/tinklas_po_gedimo.svg` atsidaro naršyklėje.

Parametrus galima pakeisti nekeičiant failų:

```
python demo.py --max-ilgis 25            # griežtesnė maršruto riba
python demo.py --max-ilgis 20            # riba, kurios įvykdyti neįmanoma
python demo.py --gedimas P1 P4           # sugenda jungtis P1 – P4
python demo.py --prioritetiniai P3 P11   # kitos prioritetinės patalpos
python demo.py --generuoti 100 --seed 7  # sintetinis pastatas iš 100 objektų
python demo.py kitas_failas.json         # kitas įvesties failas
python demo.py --generuoti 400 --atsparumas   # visų jungčių gedimų lentelė ir dideliam tinklui (lėta)
```

## 3. Testavimas

```
python -m unittest -v
```

25 testai: įprasti atvejai  ranka suskaičiuoti atsakymai, palyginimas su pilnu perrinkimu ir
Bellmano–Fordo algoritmu, ribiniai atvejai vienas objektas, nejungus tinklas, gedimas be
alternatyvos, neįvykdoma riba ir klaidinga įvestis.

## 4. Eksperimentų atkūrimas

```
python eksperimentai.py                  # 100, 400, 1600, 6400 objektų

```

Trunka apie 10 s. Sugeneruoja 4 dydžių duomenis (100, 400, 1600, 6400 objektų, po 5 sėklas),
išmatuoja laiką, atmintį bei sprendinio kokybę ir įrašo:

- `rezultatai/eksperimentai.csv` – visi matavimai;
- `rezultatai/suvestine.csv` – vidurkiai pagal dydį ir metodą;
- ekrane – augimo analizė: kiek kartų išaugo laikas padidinus dydį, palyginti su teoriniu E·log E.

Kaina ir maršrutų ilgiai visada gaunami tie patys fiksuota sėkla. Laikas ir atmintis priklauso
nuo kompiuterio.

## 5. Įvesties formatas

JSON failas, pavyzdys – `duomenys/gydymo_istaiga.json`:

```json
{
  "centras": "Spinta",
  "prioritetiniai": ["P1", "P8"],
  "max_ilgis": 30,
  "objektai": { "Spinta": [18.9, 9.1], "P1": [2.3, 3.0] },
  "jungtys": [ ["Spinta", "P6", 3.3, "lovelis"] ]
}
```

| Laukas | Reikšmė |
| --- | --- |
| `objektai` | Pavadinimas ir koordinatės `[x, y]` metrais (naudojamos tik brėžiniui) |
| `jungtys` | Galima trasa: `[objektas, objektas, ilgis m, tipas]` |
| tipas | `lovelis` – koridoriaus lovelis; `pertvara` – gręžiama pertvara; `laikanti` – gręžiama laikančioji siena |
| `centras` | Objektas, nuo kurio skaičiuojami maršrutai (ryšio spinta) |
| `prioritetiniai` | Objektai, kuriems taikoma maršruto ilgio riba |
| `max_ilgis` | Didžiausias leistinas trasos ilgis nuo centro iki prioritetinio objekto, m |

Kainos formulė: **kaina = ilgis × kaina už metrą + sienos kirtimo kaina**. Abi dalys priklauso nuo trasos tipo:

| Trasos tipas | Kaina už metrą | Sienos kirtimas |
| --- | --- | --- |
| `lovelis` – esamas koridoriaus lovelis | 1,65 €/m | 0 € |
| `pertvara` – naujas kanalas, gręžiama pertvara | 7,00 €/m | 5 € |
| `laikanti` – naujas kanalas, gręžiama laikančioji siena | 7,00 €/m | 60 € |

Iš ko šios kainos sudėtos – skyriuje „Kainų šaltiniai“.

## 6. Failai

| Failas | Paskirtis |
| --- | --- |
| `tinklas.py` | Kainos formulė, Primo ir Dijkstros algoritmai, projektavimas, gedimo analizė |
| `duomenys.py` | Įvesties nuskaitymas ir tikrinimas, duomenų generatorius su sėkla |
| `demo.py` | Demonstracija komandinėje eilutėje |
| `eksperimentai.py` | Laiko, atminties ir kokybės matavimai |
| `piesinys.py` | Tinklo brėžinys SVG formatu |
| `test_tinklas.py` | Testai |
| `duomenys/gydymo_istaiga.json` | Individualūs duomenys  gydymo įstaigos patalpų planas |
| `rezultatai/` | Sugeneruoti brėžiniai ir eksperimentų lentelės |
| `Sprendimu_Zurnalas.md` | Sprendimų žurnalas |
| `Ataskaita.md` | Trumpa techninė ataskaita |

## 7. Kaip veikia

1. Iš įvesties sudaromas grafas: viršūnės patalpos, briaunos – galimos trasos su ilgiu (m) ir kaina (€).
2. **Primas** sudaro pigiausią jungiamąjį medį.
3. **Dijkstra** tame medyje suskaičiuoja trasos ilgį iki kiekvienos prioritetinės patalpos.
4. Jei trasa ilgesnė už ribą, Dijkstra visame grafe suranda trumpiausią kelią. Jo jungtys tampa
   privalomos ir Primas kartojamas – privalomos jungtys į medį patenka visada.
5. Jei net trumpiausias kelias per ilgas, programa praneša, kad ribos įvykdyti neįmanoma.
6. Gedimui įvertinti sugedusi jungtis pašalinama ir 2–5 žingsniai kartojami.

Sudėtingumas (V – objektai, E – galimos jungtys, P – prioritetiniai objektai):

| Dalis | Laikas | Atmintis |
| --- | --- | --- |
| Primas (dvejetainė krūva) | O(E log E) | O(V + E) |
| Dijkstra (dvejetainė krūva) | O(E log V) | O(V + E) |
| Visas projektavimas | O(P · E log E) | O(V + E) |
| Gedimo analizė, viena jungtis | O(P · E log E) | O(V + E) |
| Atsparumas – visos tinklo jungtys (`demo.py`) | O(V · P · E log E) | O(V + E) |

Atsparumo lentelė visoms jungtims yra vienintelė kvadratinė dalis, todėl `demo.py` ją rodo tik iki
100 jungčių (didesniems – `--atsparumas`).

Bazinis metodas palyginimui – Dijkstros trumpiausių kelių medis (kiekviena patalpa jungiama
trumpiausiu keliu iki spintos).

## 8. Duomenys

- `duomenys/gydymo_istaiga.json` – sudaryta pagal gydymo įstaigos patalpų planą su 
  (32,5 × 10 m, 11 patalpų). Patalpų centrų koordinatės ir trasų ilgiai nustatyti pagal šį planą.
  trasos matuotos stačiais kampais, nes kabelis klojamas palei sienas, todėl jų ilgiai apytiksliai.
- Kainos yra **orientacinės**: sudėtos iš viešų kainoraščių ir parduotuvių kainų žr. „Kainų šaltiniai“.
- Prioritetinės patalpos (P1, P8) ir 30 m riba – projektinės prielaidos.
- Didesniems eksperimentams duomenis kuria generatorius `duomenys.generuoti(n, seed)`.

## 9. Kainų šaltiniai

| Formulės dalis | Reikšmė | Iš ko sudėta | Šaltiniai |
| --- | --- | --- | --- |
| `lovelis`, už metrą | 1,65 € | Cat6 kabelis 0,45 €/m + kabelio klojimas nuo 1,20 €/m | [1], [2] |
| `pertvara` ir `laikanti`, už metrą | 7,00 € | kabelis 0,45 + klojimas 1,20 + kanalo montavimas 2,40–3,60 + kanalas apie 0,7–3,6 €/m = 5–9 €/m; paimta vidurinė reikšmė | [1]–[5], [10] |
| `pertvara`, sienos kirtimas | 5,00 € | skylės sienoje iki 25 mm gręžimas: 4,80–6 € | [2], [3], [6], [7] |
| `laikanti`, sienos kirtimas | 60,00 € | deimantinis gręžimas: mažiausias užsakymas 50 € be PVM (60,50 € su PVM); atskiras skelbimas – 60 €/vnt. | [8], [9], [11] |

Šaltiniai (žiūrėta 2026-12-13):

1. Elsprendimai.eu, kompiuterinių tinklų kabeliai (Cat5e – 0,38 €/m, Cat6 – 0,45 €/m su PVM):
   <https://www.elsprendimai.eu/titulinis/prekiu-katalogas/elektros-paskirstymas-ir-instaliacija/kabeliai-su-vario-gyslomis/kompiuteriniai-tinklai>
2. UIR.lt, elektros instaliacijos montavimo ir remonto orientacinės kainos (laidų tiesimas nuo 1,20 €/m; kanalo
   montavimas 2,40–3,60 €/m; skylė iki 25 mm – 4,80 €): <https://uir.lt/elektros-instaliacijos-montavimo-remonto-orientacines-kainos/>
3. Infostatyba.lt, elektros instaliacijos darbų rinkos kainos (kanalo montavimas 2,40–3,60 €/m; skylė iki 25 mm – 4,80 €;
   kapitalinių sienų gręžimas – 6,00 €): <https://infostatyba.lt/elektros-instaliacijos-darbai/>
4. Kaina24.lt, instaliaciniai kanalai (2 m kanalas 15×10–18×18 mm – 1,33–1,87 €): <https://www.kaina24.lt/s/instaliaciniai-kanalai/>
5. AiO.lv, instaliacinis kanalas 40×25 mm (10 vnt. po 2 m – 71,49 € su PVM, t. y. apie 3,6 €/m):
   <https://aio.lv/en/product--stasinski-ls-40x25--11938651>
6. Meistrasgreitai.lt, skylių gręžimas sienoje iki 25 mm (5,00 €/vnt.): <https://meistrasgreitai.lt/paslaugu-kategorija/elektros-instaliacijos-darbai/>
7. Elektrosnamai.lt, elektros instaliacijos kaina (skylė sienoje iki 25 mm – 6 €): <https://elektrosnamai.lt/bendri/elektros-instaliacijos-kaina/>
8. Stogudengimas.lt, skylių gręžimas deimantiniais grąžtais (mažiausiai 10 € už kiaurymę, mažiausias užsakymas 50 € be PVM):
   <https://www.stogudengimas.lt/index.php/k2-items/garantija/2020-11-05-18-06-46/skyli-grezimas>
9. Ekspertai.lt, skylių gręžimo kainos (skelbimas – 60 €/vnt.): <https://www.ekspertai.lt/skyliu_grezimas/kainos>
10. Voltimeras.lt, elektros instaliacijos kainos 2026 m. (kabelio tiesimas sienomis ar lubomis nuo 1,5 €/m):
    <https://voltimeras.lt/kiek-kainuoja-elektros-instaliacija/>
11. Paslaugos.lt, skylių gręžimas ir angų pjovimas (skelbimų kainos 10–30 €, vidutiniškai 16 €):
    <https://paslaugos.lt/skyliu-grezimas-angu-pjovimas/vilniaus-rajone>


## 10. Mastelis ir ribotumai

- Primas ir Dijkstra auga kaip E·log E – 4 kartus daugiau objektų, apie 5 kartus daugiau laiko
  `eksperimentai.py` augimo analizę. 6 400 objektų hibridas suprojektuojamas per dešimtis ms.
- Hibridas Primą kartoja iki P + 1 kartų, todėl yra 5–7 kartus lėtesnis už vieną Primą.
- Privalomu daromas trumpiausias, o ne pigiausias ribą tenkinantis kelias.
- Dijkstra teisinga tik su neneigiamais ilgiais – įvestis tai tikrina. Primui neigiami svoriai netrukdo.
- Trasų ilgiai plane apytiksliai, kainos – orientacinės nuo įkainiu.

## 11. Naudotų išorinių priemonių deklaracija

 Python standartinė biblioteka (`heapq`, `json`, `random`, `math`, `time`, `tracemalloc`, `csv`, `argparse`, `unittest`), 
 Išorinės bibliotekos Nenaudotos ,
 Kainų šaltiniai: vieši kainoraščiai ir parduotuvių kainos (10 skyrius) | `tinklas.py`: `KAINA_UZ_M`, `SIENOS_KAINA`, 
 Dirbtinio intelekto priemonės (ChatGPT) dokumentacija, šaltiniu pajieška.
