# Sprendimų žurnalas

## 2026-12-13

### 1. Scenarijus ir duomenys
- **Svarstyta:** sintetinis miestelio šviesolaidžio tinklas (objektai – pastatai, kliūtis – upė).
- **Pasirinkta:** realus gydymo įstaigos patalpų planas (11 patalpų, 32,5 × 10 m).
- **Kodėl:** tikras objektų išdėstymas, rezultatą lengva patikrinti žiūrint į planą, realus panaudojimas.

### 2. Grafo modelis
- **Svarstyta:** į grafą įtraukti ir koridorių sankirtas kaip tarpines viršūnes.
- **Kas neveikė:** Primo algoritmas jungia visas viršūnes, todėl nereikalingos sankirtos būtų privalomai prijungiamos ir didintų kainą.
- **Pasirinkta:** viršūnės – tik patalpos ir ryšio spinta, trasa per koridorių aprašoma viena jungtimi su visu jos ilgiu.

### 3. Kainos formulė
- **Svarstyta:** `ilgis × kaina × sienos koeficientas`.
- **Kas netiko:** sienos gręžimo kaina nepriklauso nuo trasos ilgio, o su koeficientu trumpa trasa per laikančiąją sieną išeidavo pigesnė už apėjimą koridoriumi, nors tokią sieną gręžti brangu.
- **Pasirinkta:** `ilgis × 12 €/m + fiksuota sienos kirtimo kaina` (0 / 30 / 250 €).
