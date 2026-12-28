# Sprendimų žurnalas

## 2026-12-13

### 1. Scenarijus ir duomenys
- **Svarstyta:** sintetinis miestelio šviesolaidžio tinklas (objektai – pastatai, kliūtis – upė).
- **Pasirinkta:** realus gydymo įstaigos patalpų planas (11 patalpų, 32,5 × 10 m).
- **Kodėl:** tai tikras objektų išdėstymas, todėl sąlyga individuali; rezultatą lengva patikrinti žiūrint į planą.

### 2. Grafo modelis
- **Svarstyta:** į grafą įtraukti ir koridorių sankirtas kaip tarpines viršūnes.
- **Kas neveikė:** Primo algoritmas jungia *visas* viršūnes, todėl nereikalingos sankirtos būtų privalomai prijungiamos ir didintų kainą (tai jau būtų Šteinerio medžio uždavinys).
- **Pasirinkta:** viršūnės – tik patalpos ir ryšio spinta; trasa per koridorių aprašoma viena jungtimi su visu jos ilgiu.

### 3. Kainos formulė
- **Svarstyta:** `ilgis × kaina × sienos koeficientas`.
- **Kas netiko:** sienos gręžimo kaina nepriklauso nuo trasos ilgio, o su koeficientu trumpa trasa per laikančiąją sieną išeidavo pigesnė už apėjimą koridoriumi, nors tokią sieną gręžti brangu.
- **Pasirinkta:** `ilgis × 12 €/m + fiksuota sienos kirtimo kaina` (0 / 30 / 250 €).

### 4. Kaip sujungti Primą ir Dijkstrą
- **Pirmas variantas:** sudaryti Primo medį ir prie jo tiesiog pridėti trumpiausio kelio jungtis.
- **Kas neveikė:** tinkle atsirado ciklas ir liko nebereikalinga brangi jungtis. Pastato duomenims kaina buvo 1 396,00 € – brangiau net už bazinį metodą, jei šis tarp vienodo ilgio kelių renkasi pigesnį (1 307,60 €).
- **Pasirinkta:** trumpiausio kelio jungtys pažymimos privalomomis (laikina kaina −1) ir Primas paleidžiamas iš naujo. Rezultatas vėl yra medis, kaina 1 136,80 €.
- **Papildoma nauda:** galima įrodyti, kad Primo medžio kaina ≤ hibrido kaina ≤ Dijkstros medžio kaina (tikrina testas `test_hibridas_tarp_mst_ir_spt`).

### 5. Keli prioritetiniai objektai
- **Problema:** pridėjus privalomas jungtis antram objektui, medis pasikeičia ir pirmo objekto maršrutas gali pailgėti.
- **Sprendimas:** po kiekvieno pakeitimo iš naujo tikrinami visi prioritetiniai objektai (ciklas funkcijoje `projektuoti`); tikrina testas `test_antras_prioritetinis_nesugadina_pirmo`.

### 6. Duomenų generatorius
- **Svarstyta:** atsitiktiniai taškai, kiekvienas jungiamas su k artimiausių kaimynų.
- **Kas netiko:** reikia lyginti visas taškų poras (O(n²)) ir atskirai užtikrinti, kad grafas būtų jungus.
- **Pasirinkta:** objektai eilėmis kas 5 m, jungtys su kaimynu dešinėje ir apačioje – grafas visada jungus, generavimas O(n), o išdėstymas panašus į pastato patalpas.

## 2026-12-22
### 7. Skaičių lyginimas
- **Problema:** maršruto ilgis – slankiojo kablelio suma. Iki P1 yra 7,5 + 3,3 + 14,9 = 25,7 m, bet kompiuteris gauna 25,700000000000003, todėl esant ribai „lygiai 25,7 m“ maršrutas būtų klaidingai laikomas per ilgu.
- **Sprendimas:** lyginama su paklaida `EPS = 1e-9`; tikrina testas `test_riba_lygiai_lygi_marsrutui`.

### 8. Kainos: nuo sugalvotų prie orientacinių rinkos kainų
- **Problema:** pirmosios kainos (12 €/m visoms trasoms; sienos kirtimas 0 / 30 / 250 €) buvo sugalvotos. Palyginus su viešais kainoraščiais paaiškėjo, kad sienų kirtimas buvo 4–6 kartus per brangus, o trasa esamame lovelyje – apie 7 kartus.
- **Pirmas bandymas:** pakeisti tik skaičius – 7 €/m visoms trasoms ir 0 / 5 / 60 € už sieną.
- **Kas neveikė:** pigiausias medis pats ėjo per sienas (506,90 €) ir riba buvo tenkinama be Dijkstros pataisos, tai yra hibridas sutapo su Primo medžiu ir antrasis algoritmas nieko nebekeitė.
- **Pasirinkta:** kaina už metrą priklauso nuo trasos tipo – esamas lovelis 1,65 €/m, naujas kanalas 7 €/m; sienos kirtimas 0 / 5 / 60 €. Tai ir tikroviškiau, kabelį įverti į esamą lovelį daug pigiau nei montuoti naują kanalą.
- **Rezultatas pastatui:** Primo medis 181,88 € (trasa iki P8 – 49,8 m), hibridas 248,24 €, bazinis metodas 434,17 €. Pirmasis „naivus“ variantas iš 4 įrašo dabar kainuotų 283,88 €.
- **Ką teko pataisyti:** keturių testų laukiamas reikšmes. Ribos testas dabar tikrina patalpą P9 (3,3 + 21,6 = 24,900000000000002), nes medis pasikeitė ir trasa iki P1 nebeturi paklaidos.


### 9. Plano matmenys
- **Kas lieka apytiksliai:** trasų ilgiai duomenų faile  jie matuoti stačiais kampais tarp patalpų centrų, o tikslus kabelio ilgis priklauso nuo rozetės vietos patalpoje.

### Žinomi ribotumai
- Kai keli keliai yra vienodo ilgio, Dijkstra paima pirmą rastą, todėl bazinio metodo kaina priklauso nuo jungčių eilės faile (pastatui 434,17 €; renkantis pigesnį iš lygių kelių – 335,45 €).
- Kai dvi jungtys kainuoja vienodai (P10 – P11 ir P7 – P8, po 28,10 €), Primas renkasi pagal pavadinimų tvarką. Nuo to priklauso trasa iki P8 pigiausiame medyje: 49,8 m arba 37,0 m. Abiem atvejais riba viršijama.
- Privalomu daromas trumpiausias kelias, nors galėtų egzistuoti pigesnis kelias, kuris irgi telpa į ribą.

## 2026-12-26

### 11. Atsparumo lentelė dideliems tinklams ir augimo analizė
- **Problema:** `demo.py` kiekvienai tinklo jungčiai perprojektuoja visą tinklą – O(V · P · E log E). 400 objektų – 1,2 s, 6 400 objektų – apie 5 min. 
- **Pasirinkta:** lentelė rodoma tik iki 100 jungčių; didesniems – parametras `--atsparumas`. Sudėtingumas įrašytas į README lentelę.
- **Papildomai:** `eksperimentai.py` dydžius priima iš komandinės eilutės ir ekrane rodo augimo analizę išmatuotas laiko santykis vs teorinis E·log E – kad būtų matyti, kaip laikas keičiasi augant duomenims.

