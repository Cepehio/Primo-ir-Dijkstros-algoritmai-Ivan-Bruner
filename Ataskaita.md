

## 1. Problema ir naudotojas

Gydymo įstaigoje iš ryšio spintos reikia nutiesti kabelius į 11 patalpų. Galimos trasos žinomos iš patalpų plano:
koridoriaus loveliai (pigu), nauji kanalai per pertvaras (brangiau) ir per laikančiąsias sienas (brangiausia).
Reikia:

1. sujungti visas patalpas **mažiausia kaina**;
2. dviem prioritetinėms patalpoms (P1 – procedūrinė, P8 – registratūra) užtikrinti, kad kabelio trasa nuo spintos
   **neviršytų 30 m** (signalo kokybė, montavimo norma);
3. žinoti, **kas nutiks nutrūkus jungčiai** ir kiek kainuos alternatyva.

**Naudotojas** –IT skyrius ir tinklą montuojanti įmonė, rengianti trasų projektą ir sąmatą.
**Įvestis:** JSON failas patalpos su koordinatėmis, galimos trasos su ilgiu ir tipu, centras, prioritetinės patalpos,
riba. **Išvestis:** trasų rinkinys, jo kaina, maršrutai iki prioritetinių patalpų, palyginimas su baziniu metodu,
gedimo alternatyva, SVG brėžinys. **Vertės rodikliai:** kaina €, trasos ilgis m, ar tenkinama riba, skaičiavimo laikas
ir atmintis.

## 2. Duomenys ir individuali sąlyga

- Realus patalpų planas (32,5 × 10 m, 11 patalpų + spinta, 20 galimų trasų). Trasos matuotos stačiais kampais palei
  sienas, todėl ilgiai apytiksliai.
- **Kainos formulė:** `kaina = ilgis × kaina_už_metrą(tipas) + sienos_kirtimas(tipas)`:
  lovelis 1,65 €/m + 0 €; pertvara 7 €/m + 5 €; laikančioji siena 7 €/m + 60 €. Kainos sudėtos iš viešų
  kainoraščių (README, 9 skyrius).
- **Prioritetinės patalpos** P1 ir P8, riba 30 m.
- Didesniems bandymams – generatorius su fiksuota sėkla: patalpos eilėmis kas 5 m su poslinkiu, jungtys su kaimynu
  dešinėje ir apačioje (kartais įstrižai), ilgiai stačiais kampais, riba – 1,5 × tiesioginis atstumas iki tolimesnės
  prioritetinės patalpos.

## 3. Algoritmai ir jų vaidmuo

| Žingsnis | Algoritmas | Svoris | Kodėl |
|---|---|---|---|
| Pigiausias jungiantis tinklas | **Primas**  | kaina € | MST – būtent „sujungti visus kuo pigiau"; medis auga nuo spintos |
| Trasų ilgiai medyje | **Dijkstra** | ilgis m | vienas šaltinis (spinta) į visas patalpas; ilgiai ≥ 0 |
| Trumpiausias įmanomas kelias | Dijkstra visame grafe | ilgis m | parodo, ar riba apskritai pasiekiama, ir kurios jungtys būtinos |
| Hibridas | Primas su privalomomis jungtimis | kaina € | trumpiausio kelio jungtys gauna laikiną kainą −1, Primas jas paima visada, rezultatas vėl **medis** |
| Bazinis metodas | Dijkstros trumpiausių kelių medis (SPT) | ilgis m | kiekviena patalpa trumpiausiu keliu – geriausi ilgiai, didžiausia kaina |
| Gedimas | jungtis pašalinama, viskas kartojama | – | alternatyva ir jos kaina |


**Sudėtingumas** (V – objektai, E – galimos trasos, P – prioritetinės patalpos):

| Dalis | Laikas | Atmintis | Pastaba |
|---|---|---|---|
| Primas | O(E log E) | O(V + E) | krūva su pasenusiais įrašais (tingus šalinimas) |
| Dijkstra | O(E log V) | O(V + E) | atstumų ir rodyklių žodynai + krūva |
| Projektavimas (hibridas) | O(P · E log E) | O(V + E) | Primas kartojamas iki P + 1 kartų |
| Gedimas, viena jungtis | O(P · E log E) | O(V + E) | visas projektavimas be jungties |
| Atsparumas, visos jungtys | O(V · P · E log E) | O(V + E) | vienintelė kvadratinė dalis; rodoma tik iki 100 jungčių |
| Generatorius | O(V) | O(V + E) | tinklelis, be atstumų tarp visų porų |

## 4. Architektūra

```
JSON / generatorius → patikra (duomenys.py) → grafas su ilgiu ir kaina (tinklas.py)
   → PRIMAS (kaina) → DIJKSTRA medyje (ilgiai iki prioritetų)
   → riba tenkinama? taip → rezultatas
                     ne  → trumpiausio kelio jungtys privalomos (kaina −1) → PRIMAS iš naujo → tikrinti vėl
   → bazinis metodas: SPT (Dijkstra visame grafe)
   → gedimas: jungtis lauk → visas ciklas iš naujo
   → išvestis: konsolė, SVG, CSV
```

## 5. Eksperimentai

Protokolas: `python eksperimentai.py` – 4 dydžiai × 5 sėklos, laikas – mažiausias iš 3 matavimų, atmintis –
`tracemalloc` pikas atskiru paleidimu (matavimo įrankis lėtina kodą). Python 3.13, 2 branduoliai. Pilni duomenys –
`rezultatai/eksperimentai.csv`, vidurkiai – `rezultatai/suvestine.csv`.

| Objektų | Jungčių | Primas, ms | Dijkstra, ms | Hibridas, ms | Primo atmintis, KB | Hibrido atmintis, KB | Hibrido kaina, % nuo MST | Ribą tenkina MST / hibridas |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 100 | 203 | 0,10 | 0,23 | 1,04 | 19 | 63 | 117,6 | 1/5 · 5/5 |
| 400 | 870 | 0,36 | 0,37 | 1,80 | 76 | 259 | 106,6 | 0/5 · 5/5 |
| 1 600 | 3 579 | 2,05 | 1,75 | 10,51 | 302 | 1 081 | 105,2 | 0/5 · 5/5 |
| 6 400 | 14 502 | 7,56 | 6,16 | 51,79 | 1 701 | 5 137 | 103,1 | 0/5 · 5/5 |

Realus planas: MST 181,88 € iki P8 – 49,8 m, riba viršyta, SPT 434,17 € (riba tenkinama), hibridas 248,24 €
(riba tenkinama; +36,5 % nuo MST, −43 % nuo SPT).

Padidinus dydį 4 kartus, Primo ir Dijkstros laikas auga 4–6 kartus
(400 → 1600: 5,7× ir 4,7×, teorija E·log E ≈ 5,0×); mažiausiam dydžiui santykiai iškraipyti
pastovių interpretatoriaus sąnaudų. Hibridas 5–10 kartų lėtesnis už vieną Primą, nes Primas
kartojamas ir kopijuojamas grafas. Pigiausias medis ribą tenkino 1 kartą iš 20, hibridas – 20 iš 20,
kainuodamas 3–18 % daugiau; SPT ribą tenkina visada, bet kainuoja ~3 kartus daugiau.

## 6. Ribiniai atvejai (padengti testais)

Vienas objektas; prioritetinė patalpa = centras; nejungus tinklas (aiški klaida); gedimas be alternatyvos; riba
neįvykdoma net trumpiausiu keliu (įspėjimas, programa nelūžta); riba lygi maršrutui (slankiojo kablelio paklaida,
`EPS`); antras prioritetas nesugadina pirmo; klaidinga įvestis – trūkstami laukai, neigiamas ar nulinis ilgis,
nežinomas objektas ar trasos tipas, pakartota jungtis, blogas JSON, nesamas failas.

## 7. Ribotumai ir rizikos

- Privalomu daromas trumpiausias, o ne pigiausias ribą tenkinantis kelias – hibridas ne visada pats pigiausias.
- Kai keli keliai ar jungtys lygūs, rezultatas priklauso nuo įvesties tvarkos.
- Grafas žodynuose: paprasta, bet viena jungtis užima kelis šimtus baitų. Milijonams objektų – masyvai ir
  kompiliuota kalba; algoritmai tie patys. Atsparumo lentelė visoms jungtims – kvadratinė.
- Trasų ilgiai ir kainos apytiksliai; hibridas – medis, todėl iki alternatyvos įrengimo gedimas atkerta patalpas.

## 8. Išvados

Vien Primas duoda pigiausią tinklą, bet beveik niekada netenkina trasos ribos, vien Dijkstra tenkina ribą, bet
kainuoja 2,4–3,3 karto daugiau. Hibridas – Primas su Dijkstros rastomis privalomomis jungtimis – ribą tenkina visada
ir kainuoja tik 3–18 % (realiam planui 36,5 %) daugiau už pigiausią medį. Laikas auga beveik tiesiškai, 6 400 objektų
suprojektuojama per dešimtis milisekundžių. 
