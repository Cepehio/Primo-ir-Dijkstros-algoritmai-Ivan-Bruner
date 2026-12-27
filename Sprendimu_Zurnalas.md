
## 2026-12-20

### 1. Scenarijus ir duomenys
- **Svarstyta:** sintetinis miestelio šviesolaidžio tinklas objektai – pastatai, kliūtis – upė.
- **Pasirinkta:** realus gydymo įstaigos patalpų planas 11 patalpų, 32,5 × 10 m.
- **Kodėl:** tikras objektų išdėstymas, rezultatą lengva patikrinti žiūrint į planą.

### 2. Grafo modelis
- **Svarstyta:** į grafą įtraukti ir koridorių sankirtas kaip tarpines viršūnes.
- **Kas neveikė:** Primo algoritmas jungia visas viršūnes, todėl nereikalingos sankirtos būtų privalomai prijungiamos ir didintų kainą.
- **Pasirinkta:** viršūnės tik patalpos ir ryšio spinta, trasa per koridorių aprašoma viena jungtimi su visu jos ilgiu.

### 3. Kainos formulė
- **Svarstyta:** `ilgis × kaina × sienos koeficientas`.
- **Kas netiko:** sienos gręžimo kaina nepriklauso nuo trasos ilgio, o su koeficientu trumpa trasa per laikančiąją sieną išeidavo pigesnė už apėjimą koridoriumi, nors tokią sieną gręžti brangu.
- **Pasirinkta:** `ilgis × 12 €/m + fiksuota sienos kirtimo kaina` (0 / 30 / 250 €).

### 4. Kaip sujungti Primą ir Dijkstrą
- **Pirmas variantas:** sudaryti Primo medį ir prie jo tiesiog pridėti trumpiausio kelio jungtis.
- **Kas neveikė:** tinkle atsirado ciklas ir liko nebereikalinga brangi jungtis. Pastato duomenims kaina buvo 1 396,00 € brangiau net už bazinį metodą, jei šis tarp vienodo ilgio kelių renkasi pigesnį (1 307,60 €).
- **Pasirinkta:** trumpiausio kelio jungtys pažymimos privalomomis (laikina kaina −1) ir Primas paleidžiamas iš naujo. Rezultatas vėl yra medis, kaina 1 136,80 €.
- **Papildoma nauda:** galima įrodyti, kad Primo medžio kaina ≤ hibrido kaina ≤ Dijkstros medžio kaina (tikrina testas `test_hibridas_tarp_mst_ir_spt`).

### 5. Keli prioritetiniai objektai
- **Problema:** pridėjus privalomas jungtis antram objektui, medis pasikeičia ir pirmo objekto maršrutas gali pailgėti.
- **Sprendimas:** po kiekvieno pakeitimo iš naujo tikrinami visi prioritetiniai objektai ciklas funkcijoje `projektuoti`, tikrina testas `test_antras_prioritetinis_nesugadina_pirmo`.

### 6. Skaičių lyginimas
- **Problema:** maršruto ilgis slankiojo kablelio suma. Iki P1 yra 7,5 + 3,3 + 14,9 = 25,7 m, bet kompiuteris gauna 25,700000000000003, todėl esant ribai „lygiai 25,7 m“ maršrutas būtų klaidingai laikomas per ilgu.
- **Sprendimas:** lyginama su paklaida `EPS = 1e-9`; tikrina testas `test_riba_lygiai_lygi_marsrutui`.
