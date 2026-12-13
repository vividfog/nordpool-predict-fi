# F005 · Suomen sähkönkulutus ja lämmitystarve

Kysymys on, auttaako arvio kokonaiskulutuksesta ennustamaan Suomen hintaa, kun mallissa on jo 29 lämpötilaa. Lämmitystarve vaikuttaa apumallin kautta. Kokeesta ei voi päätellä yksin lämmityksen osuutta sähkönkulutuksesta.

## Asetelma

- [F001:n kuusi tietokantaversiota](../F001/README.md), sama [vertailuajuri](../benchmark/README.md) ja samat 906 tuntilukemaa. A:n ennusteet käytettiin uudelleen [F002:n](../F002/README.md) perusmallista. B on uusi sovitus, jossa on 90 alkuperäistä muuttujaa ja FI_LoadMW. Muita uusia hintaominaisuuksia ei lisätty. Mallin satunnainen sarakeotanta voi muuttua.
- [Fraunhofer ISE, Energy-Charts](https://api.energy-charts.info/) (CC BY 4.0), public_power, country=fi, load, MW. Suomen päivät 1.1.2023–11.12.2026. Aineistossa oli 34 584 tuntikeskiarvoa ilman puuttuvia tunteja. Mahdollisia jälkikorjauksia ei voi poistaa. Alkuperäisiä julkaisuaikoja ei ollut saatavilla.
- Jokainen ennusteajo alkaa torstaina klo 04 UTC. Todellista kulutusta saa käyttää ennen keskiviikon alkua UTC-ajassa. Sen jälkeen myös koulutusjoukon viimeiset tunnit saavat laskennallisen arvion. Kaikki tulevat lämpötilat ja kalenterikoodit tulevat kyseisen version omasta kopiosta.
- [Ridge-apumalli](demand.py) sovitetaan kerran lähtöhetkeä kohti. Piirteet ovat vakio, paikallinen viikon tunti (168), kuukausi (12), kaksi pyhäpäiväkoodia, vuositrendi sekä jokaisen 29 aseman lämpötila T ja lämmitystarpeen muunnokset max(12−T, 0) ja max(−5−T, 0). Yhteensä 271 saraketta. Kertoimien neliörangaistus 2, vakiota ei rangaista. Asteiden kynnysarvot ovat kokeen oletuksia.
- Tuotannon XGBoost CPU 3.0.5, yksi säie, siemen 42, erillinen puumäärän valinta ja uudelleensovitus kullakin lähtöhetkellä. B:n koulutuksessa käytetään pääosin mitattua kulutusta ja ennustamisessa aina arviota. Kulutus voi riippua hinnasta, joten toteutunut kulutus ei ole hintahuutokauppaa edeltävä syöte.
- Lisädiagnostiikassa sama B saa jälkikäteen toteutuneen kulutuksen. Tämä tarkistus koskee vain viittä kokonaista ajoa (835 tuntia). Siihen voi sisältyä hinnan ohjaamaa kysyntäjoustoa. Tulosta ei käytetä tuotantoennusteena.

## Ajo repositorion juuresta

```sh
python -m unittest discover -s research/tests -v
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m research.features.benchmark --candidate F005
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python -m research.features.F005.diagnostics 2026-12-10
```

Vertailuajuri sovittaa A:n ja B:n. Diagnostiikka sovittaa vain B:n yhdelle ajolle ja tallentaa sarakkeet FI_LoadMW, B, actualMW, oracle ja truth paikalliseen research/.cache/F005/-hakemistoon. Lisää --offline, jos lähteet ovat välimuistissa. Lähteiden haut eivät vaadi avaimia. Jetsonin suorituskykyä ei mitattu.

## Kulutusarvion tarkistus

Viidellä kokonaisella viikolla kulutuksen MAE oli 617 MW ja korrelaatio 0,610. Lähtöhetkittäin virheet olivat 617, 837, 524, 399 ja 707 MW. Päivittäin D+1–7 virheet olivat 538, 649, 693, 570, 761, 613 ja 492 MW. Kaikki lähtöpäivät ovat torstaita. Viikonpäivä ja ennustepituus sekoittuvat.

[Energy-Chartsin myöhemmät vuorokausiennusteet](https://api.energy-charts.info/v2/public_power_forecast?country=fi&production_type=load&forecast_type=day-ahead&start=2026-12-11&end=2026-12-14) ovat erillinen tarkistus. Niitä ei annettu hintamallille. Klo 18–24 Suomen kulutuksen vuorokausiennuste oli lauantaille 12.12. noin 12 341 MW ja sunnuntaille 13.12. noin 12 326 MW. F005 arvioi 10.12. näille jaksoille 12 470 ja 12 057 MW. Kulutusarvion samankaltaisuus ei selitä iltojen suurta hintaeroa.

## Tulos 13.12.2026

**Päätös.** Ei tuotantoon. Keskimääräinen absoluuttinen hintavirhe pieneni 0,55 %. B voitti vain kahdessa lähtöhetkessä kuudesta ja 19 päivänä 38:sta. Ilman 3.12. alkanutta ajoa MAE kasvoi 0,0065 snt/kWh. Kaikki virheet alla ovat snt/kWh.

| Ennakko | Tunnit | A MAE | B MAE | A RMSE | B RMSE |
|---|---:|---:|---:|---:|---:|
| D+1 | 138 | 4,1041 | 4,0893 | 5,3766 | 5,5291 |
| D+2 | 144 | 2,2122 | 2,0646 | 2,7838 | 2,6452 |
| D+3 | 144 | 2,2467 | 2,3580 | 3,0679 | 3,2378 |
| D+4 | 120 | 5,9430 | 6,0678 | 8,0319 | 8,1839 |
| D+5 | 120 | 8,3968 | 8,3009 | 10,9869 | 10,9327 |
| D+6 | 120 | 10,1146 | 10,1983 | 12,3940 | 12,5931 |
| D+7 | 120 | 8,6449 | 8,3552 | 11,0625 | 10,5436 |
| Kaikki | 906 | 5,7178 | 5,6864 | 8,2595 | 8,2381 |

Ennuste − toteuma keskimäärin −1,671 → −1,661. Ensimmäiset viisi päivää 4,3982 → 4,3925 MAE. Viimeiset kaksi 9,3797 → 9,2768.

| Ajo | A MAE | B MAE | B toteutuneella kulutuksella |
|---|---:|---:|---:|
| 5.11. | 6,7276 | 6,7828 | 6,5559 |
| 12.11. | 6,9031 | 6,9754 | 6,9455 |
| 19.11. | 6,2515 | 6,2538 | 6,2097 |
| 26.11. | 4,9250 | 4,8175 | 4,8698 |
| 3.12. | 4,5193 | 4,3197 | 4,2543 |
| 10.12. | 3,9837 | 3,9994 | ei kattavaa toteumaa |
| Ensimmäiset 835 tuntia | 5,8653 | 5,8298 | 5,7670 |

Toteutuneen kulutuksen syöttäminen jälkikäteen pienensi B:n MAE:ta vielä 0,063. Tämä koe koskee yhtä sovitettua mallia per lähtöhetki. Se ei aseta yleistä ylärajaa kulutustiedon hyödyllisyydelle.

| Raja | Toteumia | A osumat | B osumat | A väärät | B väärät | A MAE | B MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| ≥15 | 233 | 63 | 57 | 43 | 44 | 12,416 | 12,393 |
| ≥25 | 78 | 12 | 12 | 4 | 3 | 17,662 | 17,407 |

Toteutuneen kalleimman 3 h jakson keskihinnan MAE kasvoi 8,472 → 8,613 ja 6 h jakson 8,403 → 8,474 (32 kokonaista päivää). Päiväkohtainen MAE parani eniten 26.11. (−0,970) ja heikkeni eniten 13.12. (+0,492).

## Lauantai ja sunnuntai 10.12. tehdystä ennusteesta

| Jakso | Arvioitu kulutus MW | Toteutunut hinta | A | B |
|---|---:|---:|---:|---:|
| 12.12. koko päivä | 12003 | 6,51 | 8,68 | 8,31 |
| 13.12. koko päivä | 12012 | 12,81 | 9,71 | 9,32 |
| 12.12. klo 18–24 | 12470 | 6,58 | 10,24 | 9,95 |
| 13.12. klo 18–24 | 12057 | 17,24 | 9,25 | 8,68 |

Jälkitarkistuksen [FI](https://api.energy-charts.info/v2/public_power_forecast?country=fi&production_type=wind_onshore&forecast_type=day-ahead&start=2026-12-11&end=2026-12-14) ja [SE](https://api.energy-charts.info/v2/public_power_forecast?country=se&production_type=wind_onshore&forecast_type=day-ahead&start=2026-12-11&end=2026-12-14) -maatuuliennusteet laskivat iltojen välillä noin 1 159 ja 3 764 MW. Ruotsin [kulutusennuste](https://api.energy-charts.info/v2/public_power_forecast?country=se&production_type=load&forecast_type=day-ahead&start=2026-12-11&end=2026-12-14) nousi 477 MW. Maiden kulutus miinus maatuuli kasvoi yhteensä noin 5 385 MW. Myöhemmät ennusteet eivät osoita, mitä torstaina tiedettiin. Vertaa seuraavaksi yhdistelmää parhaaseen yksittäiseen kokeeseen F002 sekä A:han. Tarkista erikseen, heikentääkö lisäys piikkien tunnistusta.
