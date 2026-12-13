# H002 · Erottuuko kallis sunnuntai halvasta lauantaista?

**13.12.2026.** Samasta 10.12. klo 06 Suomen ajan lähdöstä verrataan kahta tunnettua iltaa. Tämä on jälkianalyysi. H001:n sokko-ohje jää ennalleen. Laajemmat virheet ja hälytykset löytyvät [F007:stä](../../features/F007/README.md).

## Miten haku toimii

1. Poista molemmat hintasarakkeet syötteistä. Käytä A:n 90 koordinaattia ja F006c:n kymmentä lisäystä. Kellopiirteet muodostetaan tuotannon tavoin UTC-ajassa. Haku rajataan Suomen kellotuntiin. Herkkyyskokeessa hyväksytään myös tunti kumpaankin suuntaan.
2. Jätä epätäydelliset historiarivit pois. Kunkin kyselyn hintahistoria päättyy ennen seitsemän päivää aiemman paikallisen päivän alkua ja aina yli 168 tuntia ennen kohdetta. Käsittele jokainen tunti erikseen. Viereisten kohdetuntien hinnat eivät vaikuta hakuun.
3. Käytä painotettua euklidista Hilbert-avaruutta. Koordinaatin painokerroin on 1 / (IQR × √ryhmäkoko). Nollan tilalle tulee keskihajonta ja senkin puuttuessa vakiosarakkeelle 1. Skaalat jäädytetään ensimmäisen kohdepäivän sallittuun historiaan. [Ryhmät](cloud.py) erottavat mm. sääasemat, tuotannon, rajasiirrot ja Ruotsin kolme lisäryhmää. Ryhmäpainot ovat oletuksia. Lokakuun ensimmäisessä lähdössä molemmat lumivesisarakkeet puuttuivat koko ennusteesta, joten hydrosta käytettiin vain kahta sadesaraketta. Siinä oli 98 vaikuttavaa koordinaattia, muissa 100.
4. Muodosta hinnan mukaan parvet alle nollasta yli sataan. Luokat 0–19 ovat viiden sentin levyisiä, vasemmalta suljettuja. Sata sisältyy viimeiseen. Tulosta myös tyhjät luokat, otoskoot, lähin havainto ja kaikki raakarivit paikallisesti. Luokan etäisyys on sen lähimmän pisteen etäisyys. Yksikin havainto voi siis voittaa. Tiheillä luokilla on enemmän mahdollisuuksia voittaa.
5. Vertaa lähimmän havainnon hintaa ja viiden lähimmän eri päivämäärän mediaania. Hälytyspiste on lähimmän rajan alittavan ja lähimmän rajan saavuttavan pisteen etäisyyksien erotus. Positiivinen luku puoltaa kallista hintaa. Jos kallis parvi puuttuu, ei hälytetä. Saman tunnin ≥25 sentin vertailu puuttui 140 tunnilta 835:stä. Nämä tunnit ovat mukana tuloksissa.

## Illat klo 18–23, snt/kWh

| Menetelmä | La 12.12. | Su 13.12. | Sunnuntai miinus lauantai |
|---|---:|---:|---:|
| Toteuma | 6,58 | 17,24 | +10,65 |
| A | 10,24 | 9,25 | −1,00 |
| F002 | 11,83 | 12,12 | +0,29 |
| F006c | 11,88 | 12,40 | +0,52 |
| Lähin, 100 | 4,07 | 17,13 | +13,06 |
| Viiden mediaani | 9,93 | 10,23 | +0,30 |
| Lähin, ±1 h | 3,91 | 15,96 | +12,05 |
| Lähin, vain A:n 90 | 11,73 | 8,30 | −3,43 |
| Lähin, ilman kolmea uutta tuulta | 9,11 | 14,30 | +5,18 |
| Lähin, ilman kalenteriryhmää | 12,16 | 17,13 | +4,97 |
| Lähin, hallitseva verrokkipäivä poistettu kummaltakin erikseen | 15,42 | 11,37 | −4,05 |

Erot on laskettu ennen pyöristystä. Neljä viimeistä riviä ovat jälkikäteen valittuja herkkyyskokeita. Historiarivit ja skaalat pidetään samoina, poistettavien koordinaattien paino nollataan. Kalenterikokeessa säilyy kellotunnin rajaus.

| Klo | La toteuma | La lähin | Su toteuma | Su lähin | Su viiden mediaani | Su F006c |
|---|---:|---:|---:|---:|---:|---:|
| 18 | 6,84 | 2,97 | 17,65 | 19,96 | 16,51 | 15,78 |
| 19 | 6,91 | 2,46 | 18,06 | 18,17 | 17,83 | 15,07 |
| 20 | 6,80 | 2,35 | 17,18 | 17,75 | 10,50 | 13,08 |
| 21 | 6,11 | 2,21 | 15,83 | 16,31 | 9,57 | 10,91 |
| 22 | 6,70 | 4,39 | 17,36 | 15,86 | 4,71 | 9,99 |
| 23 | 6,16 | 10,04 | 17,34 | 14,73 | 2,25 | 9,59 |

Sunnuntain lähimmän naapurin tuntikohtainen MAE oli 1,26 ja lauantain 3,81. Sunnuntain klo 19–23 osumat tulivat kaikki 24.11.2026 ja lauantain klo 18–21 osumat 21.11.2026. Saman päivän toistuminen ei ole viisi riippumatonta onnistumista. Näiden päivien poisto kääntää tuloksen.

## Mikä siirsi pistettä klo 19?

Suomen ydinvoima ja tuontikapasiteetti olivat molemmissa ennusteissa samat. Suomen ennustettu tuulituotanto laski 3 394 → 2 781 MW, mutta asemien keskilämpötila nousi −4,05 → −2,61 °C. Malmön tuuliennuste laski 12,35 → 5,20 m/s ja Tukholman 8,54 → 6,38 m/s. Ruotsin ydinvoiman ennuste pysyi samana.

Merkitään lauantain ja sunnuntain kyselyitä x ja y sekä niiden lähimpiä pisteitä a ja b. Suureen d²(q,a) − d²(q,b) muutos on 2⟨y−x,b−a⟩. Tästä saadaan jokaisen koordinaatin osuus kahden verrokin keskinäisen järjestyksen muutokseen. Kolmen uuden tuulen osuus oli +1,210 koko muutoksesta +1,953. Suomen tuulituotannon osuus oli +0,179. Tämä selittää haun käyttäytymistä valituilla painoilla. Markkinahinnan syy jää avoimeksi.

Lauantain klo 19 kaksi lähintä hintaa olivat 2,46 ja 20,44 vain 0,039 etäisyyserolla. Sunnuntaina ensimmäiset kaksi olivat 18,17 ja 19,43 ja lähin alle 15 sentin havainto oli 0,209 kauempana kuin voittaja. Testaa jatkossa, voiko vastakkaisen parven etäisyyttä käyttää epävarmuuden mittarina.

Kun F002 jäi alle 15 sentin ja lähin havainto ylitti tai saavutti rajan, marras–joulukuun 835 tunnin joukossa oli 87 erimielisyyttä. Pienemmän etäisyyseron puoliskossa oikeita hälytyksiä oli 9/44 ja suuremman 18/43. Jälkimmäisessäkin enemmistö oli vääriä. Jako perustuu tämän otoksen mediaaniin. Se ei ole käyttöön hyväksytty raja.

## Toisto

Käytä [F007:n](../../features/F007/README.md) ympäristöä ja lähtöversioita. Ensimmäinen komento tuottaa myös vertailurivit F007:lle. Viimeinen näyttää yksittäisen tuntihaun paikallisesti. Jätä --offline pois ensimmäisellä haulla, jos aineistoja puuttuu.

```sh
python -m research.hilbert.H002.cloud --offline
python -m research.hilbert.H002.check
python -m research.hilbert.H002.cloud --offline --day 2026-12-10 --hour "2026-12-13 19:00"
```
