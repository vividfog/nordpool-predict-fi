# F006 · Ruotsin lämpötila, tuuli ja ydinvoimatuotanto yhdessä

Kysymys on, tuovatko kolme eteläisempää tuulipistettä ja Ruotsin ydinvoimatuotannon viimeisin taso lisäarvoa kuuden lämpötilan rinnalla. Sama Suomen perusmalli säilyy jokaisessa kokeessa.

| Malli | Lisäykset perusmalliin | Sarakkeita |
|---|---|---:|
| A | Ei lisäyksiä | 90 |
| F002 | 6 lämpötilaa | 96 |
| F006a | F002 ja Ruotsin ydinvoima | 97 |
| F006b | F002 ja 3 tuulennopeutta | 99 |
| F006c | F002, 3 tuulennopeutta ja Ruotsin ydinvoima | 100 |

## Asetelma

- Kuusi [lukittua tietokantaversiota](../F001/README.md) ja samat 906 tuntia kuin aiemmissa kokeissa. A ja F002 ovat [F002-ajojen](../F002/README.md) tallennetut tuntiennusteet. Uudet mallit koulutettiin kullekin lähtöhetkelle erikseen, yhteensä 18 kaksivaiheista koulutusta. XGBoost CPU 3.0.5, yksi säie mallia kohti, siemen 42, tuotannon puumäärän valinta ja skaalaus. Muuttujien lisääminen vaikuttaa myös satunnaiseen sarakeotantaan.
- Tuuli on [Open-Meteon](https://open-meteo.com/) GFS Global -mallin nopeus 100 metrissä (m/s) Tukholman (59,33 / 18,07), Malmön (55,6 / 13) ja Göteborgin (57,7 / 12) seuduilla. Nämä ovat F002:n pisteet 4–6. Perusmallin kolme aiempaa Ruotsin tuulipistettä säilyvät. Uudet pisteet eivät ole tuotantokapasiteetilla painotettu otos tuulipuistoista.
- [Lyhyiden ennusteiden arkisto](https://open-meteo.com/en/docs/historical-forecast-api) päättyy edeltävän keskiviikon klo 18 UTC rajaan. Rajalta alkaen käytetään yksinomaan [saman klo 18 GFS-ajon](https://open-meteo.com/en/docs/single-runs-api) tietoja. Oletetaan niiden olleen saatavilla torstaina klo 04 UTC. Lämpötilat ja tuuli haetaan samasta vastauksesta. CC BY 4.0, [käyttöehdot](https://open-meteo.com/en/terms).
- [F004a](../F004/README.md) käyttää Fraunhofer ISE:n [Energy-Charts](https://api.energy-charts.info/) -aineistoa (CC BY 4.0). Viimeistä ennen lähtöpäivän klo 00 UTC havaittua ydinvoimatehoa jatketaan tulevaisuuteen. Tämä ei sisällä tulevien seisokkien tai käynnistysten ilmoituksia. Mahdollisia jälkikorjauksia ei voitu sulkea pois.
- Kaikki ajot alkavat torstaina. Viikonpäivän ja ennustepituuden vaikutuksia ei voi erottaa. Näitä tapauksia on katsottu useasti. Vahvista lupaavat löydökset uudella aineistolla ennen tuotantopäätöstä.

## Toisto

Aja repositorion juuresta [vertailuajurin ympäristössä](../benchmark/README.md). Jos alkuperäisiä vertailurivejä ei ole tallessa, muodosta ensin F002. Yksittäistä ehdokasta voi myös verrata A:han suoraan vaihtamalla valitsimeksi F006a, F006b tai F006c.

```sh
python -m unittest discover -s research/tests -v
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m research.features.benchmark --candidate F002
```

Anna F002-ajon tulostama hakemisto ympäristömuuttujassa BASE. Jos käytät aiempaa ajoa, tarkista myös koodiversio. Ajuri tarkistaa päivämäärät, rivimäärät, toimitustunnit, toteumat ja tallennetun ennusteen. Se ei pysty todentamaan aiemman mallin kaikkia asetuksia CSV-tiedostosta.

```sh
for day in 2026-11-05 2026-11-12 2026-11-19 2026-11-26 2026-12-03 2026-12-10
do
    python -m research.features.F006.replay "$day" "$BASE/$day.csv"
done
```

Kukin ajo tulostaa oman paikallisen hakemistonsa. Lisää --offline, jos F002:n syötteet ja Energy-Chartsin Ruotsin historia ovat jo välimuistissa. Anna kuusi valmistunutta CSV-tiedostoa komennolle `python -m research.features.F006.report`. Jos hakemistossa on vain yksi täysi sarja, riittää seuraava komento.

```sh
python -m research.features.F006.report research/.cache/F006/*/*.csv
```

## Tulokset 13.12.2026

**Päätös.** Säilytä F002 vertailuehdokkaana. Yksikään yhdistelmä ei parantanut sen koko jakson MAE:ta. Järjestys F002:n ja kunkin yhdistelmän välillä säilyi, kun mikä tahansa yksi lähtöhetki poistettiin. F002:n etu perusmalliin nähden katosi ilman 19.11. ajoa. Ei tuotantopäätöstä tällä otoksella.

Virheet ovat snt/kWh. Bias on ennuste miinus toteuma. Viimeiset sarakkeet ovat päivän toteutuneen kalleimman yhtenäisen jakson keskihinnan MAE 32 täydeltä päivältä. Ikkuna valitaan toteumasta vain pisteytykseen.

| Malli | MAE | RMSE | Bias | MAE D+1–5 | MAE D+6–7 | 3 h | 6 h |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 5,7178 | 8,2595 | −1,6708 | 4,3982 | 9,3797 | 8,4715 | 8,4028 |
| F002 | 5,5917 | 8,3132 | −1,5880 | 3,9881 | 10,0417 | 8,4725 | 8,1401 |
| F006a | 5,7311 | 8,2436 | −1,0837 | 4,2635 | 9,8034 | 8,2773 | 8,0209 |
| F006b | 5,6754 | 8,4264 | −1,5832 | 3,9599 | 10,4358 | 8,6247 | 8,3101 |
| F006c | 5,7664 | 8,3443 | −1,0528 | 4,1950 | 10,1270 | 8,3456 | 8,0880 |

| Ennakko | Tunnit | A MAE | F002 | F006a | F006b | F006c |
|---|---:|---:|---:|---:|---:|---:|
| D+1 | 138 | 4,1041 | 3,7392 | 4,0618 | 3,6895 | 4,0584 |
| D+2 | 144 | 2,2122 | 2,1094 | 2,4752 | 2,0798 | 2,4537 |
| D+3 | 144 | 2,2467 | 1,4837 | 1,7315 | 1,6401 | 1,6480 |
| D+4 | 120 | 5,9430 | 5,3890 | 5,8759 | 5,4482 | 5,7336 |
| D+5 | 120 | 8,3968 | 8,1329 | 8,0676 | 7,8224 | 7,9593 |
| D+6 | 120 | 10,1146 | 10,4743 | 10,2427 | 10,8914 | 10,4271 |
| D+7 | 120 | 8,6449 | 9,6091 | 9,3641 | 9,9803 | 9,8269 |

| Lähtö | Tunnit | A MAE | F002 | F006a | F006b | F006c |
|---|---:|---:|---:|---:|---:|---:|
| 5.11. | 167 | 6,7276 | 6,7933 | 6,8181 | 6,8799 | 6,7653 |
| 12.11. | 167 | 6,9031 | 7,0457 | 7,0663 | 7,2585 | 7,3725 |
| 19.11. | 167 | 6,2515 | 5,4003 | 5,6917 | 5,4641 | 5,7082 |
| 26.11. | 167 | 4,9250 | 5,0392 | 5,0005 | 5,0382 | 5,0065 |
| 3.12. | 167 | 4,5193 | 4,3909 | 4,7263 | 4,5306 | 4,7499 |
| 10.12. | 71 | 3,9837 | 3,9192 | 4,2079 | 3,8071 | 3,9544 |

D+1–5:n 666 tunnilla F006b paransi F002:ta 0,0282 snt/kWh. Se voitti vain kahdessa lähtöhetkessä kuudesta tällä rajauksella. Ilman 26.11. lähtöä F006b heikensi tulosta 0,0449. Kaikilla 38 päivällä F006a voitti F002:n 14 kertaa, F006b 16 ja F006c 14.

## Piikkien tunnistus

Toteuma saavutti 15 sentin rajan 233 kertaa ja 25 sentin rajan 78 kertaa. Virhe lasketaan kaikilta rajan saavuttaneilta toteumatunneilta. Osuma edellyttää, että myös ennuste saavuttaa rajan samalla tunnilla.

| Malli | ≥15 osumat | Väärät | MAE ≥15 | ≥25 osumat | Väärät | MAE ≥25 |
|---|---:|---:|---:|---:|---:|---:|
| A | 63 | 43 | 12,416 | 12 | 4 | 17,662 |
| F002 | 69 | 40 | 12,119 | 13 | 5 | 17,390 |
| F006a | 80 | 55 | 11,494 | 13 | 9 | 16,361 |
| F006b | 62 | 41 | 12,340 | 12 | 4 | 17,927 |
| F006c | 80 | 58 | 11,594 | 12 | 7 | 16,603 |

F006a pienensi kalliiden tuntien hintavirhettä, mutta kasvatti väärien hälytysten määrää. Tarkista seuraavaksi osumat samalla väärien hälytysten määrällä erillisellä aineistolla. Näin erotat yleisen ennustetason nousun paremmasta kyvystä erottaa kallis tunti halvasta.

## Tunnettu viikonloppu, 10.12. lähtö

| Malli | 12.12. klo 18–24 | 13.12. klo 18–24 | 13.12. päiväkeskiarvo | 13.12. tuntien MAE |
|---|---:|---:|---:|---:|
| Toteuma | 6,58 | 17,24 | 12,81 | – |
| A | 10,24 | 9,25 | 9,71 | 3,22 |
| F002 | 11,83 | 12,12 | 12,37 | 2,34 |
| F006a | 12,54 | 12,33 | 13,04 | 2,81 |
| F006b | 11,34 | 11,55 | 11,87 | 2,33 |
| F006c | 11,88 | 12,40 | 12,67 | 2,46 |

Malmön seudun tuuliennuste oli lauantai-illalle 11,51 ja sunnuntai-illalle 5,00 m/s. F006b:n iltahintojen ero jäi 0,21 senttiin, kun toteumien ero oli 10,65. F006c ennusti sunnuntaille klo 00–06 keskimäärin 9,98 toteuman ollessa 7,62. Illan ennuste alitti toteuman 4,83 sentillä. Päiväkeskiarvon pieni virhe peitti vastakkaissuuntaisia tuntivirheitä.
