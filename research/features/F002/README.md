# F002 · Ruotsin lämpötilat suoraan Suomen hintamalliin

Voiko kuusi ruotsalaista lämpötilaa erottaa kalliit tunnit halvoista paremmin kuin Suomen nykyiset sää- ja tuotantotiedot yksin? Tarkastelussa ovat koko otoksen hintavirhe, vaikutus eri viikkoina ja kyky tunnistaa piikit.

## Asetelma

- [Vertailuajuri](../benchmark/README.md) kouluttaa kummankin hintamallin erikseen kullekin lähtöhetkelle. Suomen muuttujat ja tuotannon jälkikäsittely pysyvät samoina. A käyttää 90 saraketta. B lisää kuusi lämpötilaa. Suomen lämpötilojen keskiarvo ja varianssi lasketaan edelleen vain Suomen asemista. F001:n kuormitusarviota ei lisätä.
- [Open-Meteo](https://open-meteo.com/) ja GFS Global, 2 m lämpötila °C, CC BY 4.0, [käyttöehdot](https://open-meteo.com/en/terms). Pisteet ovat samassa [järjestyksessä](../sources.py) kuin F001:ssä. Ne edustavat Markbygdenin, Blaklidenin, Häjsbergetin, Tukholman, Malmön ja Göteborgin seutuja.
- Historiassa käytetään [lyhyiden ennusteiden arkistoa](https://open-meteo.com/en/docs/historical-forecast-api) edellisen päivän klo 18 UTC asti, raja pois lukien. Tuosta tunnista alkaen käytetään vain [kyseistä GFS-ajoa](https://open-meteo.com/en/docs/single-runs-api) myös koulutusjoukon viimeisille tunneille. Klo 04 UTC alkava vertailu olettaa tämän sääajon olleen käytettävissä. Alkuperäistä saapumisaikaa ei ole tallennettu.
- Käytössä ovat samat [kuusi aineistoversiota](../F001/README.md) ja samat toteumat kuin F001:ssä. Kaikki lähtöpäivät ovat torstaita. Perjantain ja D+1:n vaikutusta ei voi erottaa. Sama rajoite koskee muitakin ennustepäiviä.
- XGBoost CPU 3.0.5, yksi säie mallia kohti, siemen 42, tuotannon puumäärän valinta ja uudelleensovitus. Lisäsarakkeet voivat vaikuttaa puiden satunnaiseen sarakeotantaan. Yksittäistä eroa ei voi lukea suoraan lämpötilan syyvaikutukseksi.

## Toisto repositorion juuresta

```sh
python -m unittest discover -s research/tests -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m research.features.benchmark --candidate F002
```

Lisää --offline, jos kaikki lähdeaineistot on haettu. Tarkista ajurin tulostamasta hakemistosta summary.json. Anna sama hakemisto komennolle `python -m research.features.F002.diagnostics HAKEMISTO`. Jos lähtöpäivät on ajettu erikseen, anna kuusi hakemistoa välilyönnein eroteltuna. Älä yhdistä päällekkäisiä ajoja.

## Tulokset 13.12.2026

**Päätös.** Säilytä lämpötilat ehdokkaana jatkokokeeseen. Tuotantomalli pysyy ennallaan. D+1–5 näyttää lupaavalta. Koko jakson hyöty riippuu yhdestä lähtöhetkestä, eikä otos riitä valitsemaan tuotannon ennustepituusrajaa.

Kaikki kuusi paria koulutettiin täysillä asetuksilla. MAE ja RMSE ovat snt/kWh. A on uudelleen koulutettu perusmalli, B sisältää lämpötilat. Jetson on arkistoon tallennettu ennuste.

| Ennakko | Tunnit | Jetson MAE | A MAE | B MAE | A RMSE | B RMSE |
|---|---:|---:|---:|---:|---:|---:|
| D+1 | 138 | 3,952 | 4,104 | 3,739 | 5,377 | 5,046 |
| D+2 | 144 | 1,996 | 2,212 | 2,109 | 2,784 | 2,967 |
| D+3 | 144 | 2,242 | 2,247 | 1,484 | 3,068 | 1,956 |
| D+4 | 120 | 5,992 | 5,943 | 5,389 | 8,032 | 7,864 |
| D+5 | 120 | 8,496 | 8,397 | 8,133 | 10,987 | 11,067 |
| D+6 | 120 | 9,986 | 10,115 | 10,474 | 12,394 | 12,387 |
| D+7 | 120 | 8,605 | 8,645 | 9,609 | 11,063 | 11,815 |
| Yhteensä | 906 | 5,6567 | 5,7178 | 5,5917 | 8,2595 | 8,3132 |

| Lähtö | Tunnit | A MAE | B MAE | Muutos D+1–5 | Muutos D+3 |
|---|---:|---:|---:|---:|---:|
| 5.11. | 167 | 6,7276 | 6,7933 | +0,0045 | −0,0325 |
| 12.11. | 167 | 6,9031 | 7,0457 | +0,0088 | −0,0536 |
| 19.11. | 167 | 6,2515 | 5,4003 | −1,1855 | −2,2508 |
| 26.11. | 167 | 4,9250 | 5,0392 | −0,6016 | −1,0357 |
| 3.12. | 167 | 4,5193 | 4,3909 | −0,4833 | −0,3253 |
| 10.12. | 71 | 3,9837 | 3,9192 | −0,0645 | −0,8805 |

Muutokset ovat B − A. B voitti 24 päivänä 38:sta ja kolmessa ajossa kuudesta. Ilman 19.11. alkanutta ajoa koko jakson MAE kasvoi 0,0377 snt/kWh. D+1–5:n MAE pieneni 4,3982 → 3,9881 (666 tuntia), ja parannusta jäi 0,2415–0,5013 snt/kWh poistettaessa mikä tahansa yksittäinen ajo. D+6–7 heikkeni 9,3797 → 10,0417 (240 tuntia). Kaikki kuusi sunnuntaita paranivat, mutta ne olivat aina D+3. Viimeisessä ajossa käytettävissä oli vain kolme ennustepäivää.

Ennuste − toteuma keskimäärin oli A:lla −1,6708 ja B:llä −1,5880. Ennen skaalausta MAE oli 5,7009 → 5,5764. Koko otoksen MAE pieneni 2,2 %, mutta RMSE kasvoi 0,7 %.

## Kalliit tunnit ja päivät

| Raja | Toteumia | A osumat | B osumat | A väärät | B väärät | A MAE | B MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| ≥15 | 233 | 63 | 69 | 43 | 40 | 12,416 | 12,119 |
| ≥25 | 78 | 12 | 13 | 4 | 5 | 17,662 | 17,389 |

Kunkin 32 kokonaisen päivän kalleimman toteutuneen kolmen tunnin jakson keskihinnan MAE oli 8,472 → 8,473. Kuudella tunnilla vastaava tulos oli 8,403 → 8,140. Ikkuna valittiin toteumasta vain pisteytykseen. Mittari ei arvioi, valitsiko malli huipun ajankohdan oikein.

**13.12. kolmen päivän ennakolla.** Päivän keskihinta oli 12,81. Jetson ennusti 9,85, A 9,71 ja B 12,37. Tuntien MAE parani 3,22 → 2,34. Päivän keskiarvossa vastakkaissuuntaiset virheet kumosivat toisiaan.

| Suomen aika | Toteuma | A | B |
|---|---:|---:|---:|
| 00–06 | 7,62 | 7,51 | 9,59 |
| 06–12 | 11,55 | 10,67 | 12,85 |
| 12–18 | 14,85 | 11,44 | 14,93 |
| 18–24 | 17,24 | 9,25 | 12,12 |

**Vastaesimerkki 12.12. samasta ajosta.** Toteuma oli 6,51, A ennusti 8,68 ja B 11,40. Tuntien MAE kasvoi 2,52 → 4,89. Myös halpa lauantai sai suuren hinnankorotuksen. Suurin päiväkohtainen heikennys osui 2.12. (+2,71 MAE) ja paras parannus 22.11. (−2,25).

Seuraava erillinen kokeilu on F004. Tarkista Ruotsin ydinvoiman saatavuuden historialliset julkaisuajat ennen mallinnusta. Kokeile F002:n yhdistämistä vasta erillisarvioinnin jälkeen.
