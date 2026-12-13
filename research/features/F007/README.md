# F007 · Tunnistaako malli kalliit tunnit samalla määrällä vääriä hälytyksiä?

**13.12.2026.** F006a sai lisää osumia myös nostamalla hälytysten määrää. Vertailut ovat A ja F002. Ehdokkaan on saatava enemmän osumia samalla väärien hälytysten budjetilla. Tarkista erikseen, säilyykö etu aiemmalla jaksolla lukitulla rajalla. Yksittäinen onnistuminen tunnetussa tapauksessa ei riitä.

## Aineisto ja rajaus

Lähtökoodi on research-haaran versio `61ef56d3a31c1ae7890bb9ea1f9eb55ed5621725`. [F006](../F006/README.md) kuvaa viisi mallia, lähteet, käyttöehdot ja ennustevuosikerrat. [H002](../../hilbert/H002/README.md) kuvaa geometrian. Kaikki hinnat ovat arvonlisäverollisia tuntihintoja snt/kWh. Sähkötin-rajapinnan EUR/MWh jaetaan kymmenellä. Lokakuun 504 tuntia täsmäsivät 5.11. kopioon alle 0,000001 sentin erolla.

| Lähtö klo 06 Suomen aikaa | data/dump.csv, Git-commit | Koulutusrivejä |
|---|---|---:|
| 1.10.2026 | `19ea0a81f6770f0033975279cc5bd046df34a6b6` | 29 789 |
| 8.10.2026 | `7ba5740914f94b9eb2fe7ba04dea6619590523ee` | 29 978 |
| 15.10.2026 | `fb524ec1192d1f6ccd858c861596fa1523a9cecc` | 30 146 |

- Kolme uutta lähtöä klo 03 UTC. Kustakin 167 arvioitavaa tuntia seuraavasta päivästä alkaen. Ensimmäinen jo hinnoiteltu keskiyö poistetaan. Ensimmäisessä lähdössä lumivesiarvot puuttuvat ennusteesta. XGBoost käsittelee ne puuttuvina.
- 15 uutta kaksivaiheista koulutusta CPU:lla, XGBoost 3.0.5, siemen 42, yksi säie mallia kohti. Jokainen lähtö käyttää omaa historiataan, tuotannon puumäärän valintaa ja uutta sovitusta, yhtä muistissa olevaa mallia koko viikolle sekä lähtöhetken skaalausta. GFS edelliseltä päivältä klo 18 UTC. Syötteiden täsmällisiä alkuperäisiä julkaisuhetkiä ei tunneta. Julkiset aineistot haettu 13.12.2026, mahdolliset jälkikorjaukset jäävät epävarmuudeksi.
- Myöhempi jakso käyttää viittä täyttä [F006-lähtöä](../F006/README.md) 5.11.–3.12. klo 04 UTC. Toimitukset 6.11.–10.12., yhteensä 835 tuntia. Lähtö 10.12. ja sen 71 tuntia pidetään erillään. Kaikki lähdöt ovat torstaita. Viikonpäivien hajautus jäi auki, sillä viikoittaisissa kopioissa ei ollut muita lähtöpäiviä. Myöhempää jaksoa on käytetty jo ehdokkaiden tutkimiseen. Tämä on ajallisesti erotettu uusinta, ei riippumaton tuotantotesti.
- Kallis tunti tarkoittaa hintaa ≥15 tai ≥25. Vääriä hälytyksiä sallitaan vastaavasti enintään 5 % tai 1 % rajan alittavista tunneista alaspäin pyöristettynä. Valitse laskevasta väärien hälytysten pistejonosta ensimmäinen budjetin ylittävä arvo. Hälytä vain sen yläpuolella. Tasapisteitä ei halkaista. H ja H±1 ovat etäisyyseroja, muut pisteet ennustehintoja.
- Lukitse raja lokakuussa ja siirrä se myöhempään jaksoon. Laske lisäksi myöhemmän jakson omalla rajalla diagnostinen vertailu. Vain jälkimmäinen vakioi väärät hälytykset myöhemmällä jaksolla. Siihen tarvitaan jo toteutuneet hinnat.

## Toisto

Aja repositorion juuresta [vertailuajurin ympäristössä](../benchmark/README.md). Valmistele ensin kuusi [F006-ajoa](../F006/README.md). Anna viimeiselle komennolle vain yksi CSV jokaista F006-lähtöä kohti. Uusinta korvaa F007:n omat paikalliset välitulokset. Verkkoa tarvitaan ensimmäisellä aineistohaulla ja lokakuun hintojen lukemiseen. Lisää --offline valmisteluun, pilvihakuun ja raporttiin, kun vastaukset ovat välimuistissa.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m unittest discover -s research/tests -v
for d in 2026-10-01 2026-10-08 2026-10-15
do
    python -m research.features.F007.october "$d" prepare
    for m in A F002 F006a F006b F006c
    do
        python -m research.features.F007.october "$d" "$m" --offline
    done
done
python -m research.hilbert.H002.cloud
python -m research.features.F007.report research/.cache/F006/*/*.csv
```

## Tulokset

Taulukoissa pari tarkoittaa osumia / vääriä hälytyksiä. Raja on lokakuussa valittu pistearvo pyöristettynä. Siirrossa käytetään täyttä tarkkuutta. Viimeisessä sarakkeessa myöhempi jakso järjestetään uudelleen sen omalla budjetilla.

### Vähintään 15 snt/kWh

Lokakuussa 46/501 ja myöhemmin 211/835 kallista tuntia.

| Malli | Raja | Lokakuu | Siirto | Sama budjetti jälkikäteen |
|---|---:|---:|---:|---:|
| A | 12.17208 | 12 / 22 | 92 / 73 | 47 / 31 |
| F002 | 11.43002 | 11 / 22 | 101 / 90 | 54 / 31 |
| F006a | 12.93407 | 12 / 22 | 99 / 69 | 53 / 31 |
| F006b | 11.83265 | 16 / 22 | 98 / 91 | 45 / 31 |
| F006c | 12.82189 | 15 / 22 | 99 / 83 | 50 / 31 |
| H | -0.00493 | 3 / 22 | 79 / 85 | 40 / 31 |
| Hpm | 0.01204 | 0 / 22 | 66 / 78 | 46 / 31 |

### Vähintään 25 snt/kWh

Lokakuussa 7/501 ja myöhemmin 78/835 kallista tuntia.

| Malli | Raja | Lokakuu | Siirto | Sama budjetti jälkikäteen |
|---|---:|---:|---:|---:|
| A | 17.60401 | 1 / 4 | 27 / 42 | 12 / 7 |
| F002 | 16.74648 | 1 / 4 | 35 / 41 | 13 / 7 |
| F006a | 17.92902 | 1 / 4 | 33 / 54 | 11 / 7 |
| F006b | 17.36443 | 0 / 4 | 27 / 39 | 13 / 7 |
| F006c | 17.63065 | 1 / 4 | 32 / 60 | 12 / 7 |
| H | -0.11316 | 0 / 4 | 36 / 38 | 1 / 7 |
| Hpm | -0.09726 | 0 / 4 | 38 / 34 | 0 / 7 |


### Hintavirheet

MAE on keskimääräinen itseisarvovirhe, RMSE neliöllisen keskivirheen neliöjuuri ja bias ennuste miinus toteuma keskimäärin. H1 käyttää lähintä pistettä ja H5 viiden eri päivän mediaania. Haku rajataan samaan kellotuntiin. D+1–7 kertoo MAE:n ennustepäivittäin. Ajuri tulostaa lisäksi lähtökohtaiset virheet, suorat hälytykset ja 3/6 tunnin huippuikkunoiden virheet.

#### Lokakuu

| Malli | MAE | RMSE | bias | D+1 | D+2 | D+3 | D+4 | D+5 | D+6 | D+7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 3.398 | 5.196 | 0.563 | 1.248 | 1.637 | 4.036 | 3.395 | 5.11 | 3.183 | 5.087 |
| F002 | 3.208 | 5.109 | 0.33 | 1.055 | 1.616 | 3.872 | 3.127 | 4.956 | 2.781 | 4.96 |
| F006a | 3.379 | 5.198 | 0.734 | 1.128 | 1.848 | 4.252 | 3.308 | 5.019 | 2.915 | 5.09 |
| F006b | 3.27 | 5.003 | 0.65 | 0.906 | 1.694 | 3.926 | 3.532 | 4.888 | 3.32 | 4.526 |
| F006c | 3.429 | 5.039 | 0.974 | 1.092 | 2.021 | 4.125 | 3.753 | 4.868 | 3.458 | 4.589 |
| H1 | 4.018 | 6.201 | -0.771 | 2.341 | 3.093 | 4.086 | 4.667 | 6.239 | 3.116 | 4.514 |
| H5 | 3.314 | 5.514 | -1.233 | 2.101 | 1.925 | 3.739 | 3.886 | 5.387 | 2.063 | 4.045 |

#### Marras–joulukuu

| Malli | MAE | RMSE | bias | D+1 | D+2 | D+3 | D+4 | D+5 | D+6 | D+7 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 5.865 | 8.478 | -1.612 | 3.663 | 2.151 | 2.051 | 5.943 | 8.397 | 10.115 | 8.645 |
| F002 | 5.734 | 8.554 | -1.732 | 3.577 | 1.553 | 1.312 | 5.389 | 8.133 | 10.474 | 9.609 |
| F006a | 5.861 | 8.47 | -1.223 | 3.998 | 1.882 | 1.516 | 5.876 | 8.068 | 10.243 | 9.364 |
| F006b | 5.834 | 8.676 | -1.681 | 3.447 | 1.649 | 1.501 | 5.448 | 7.822 | 10.891 | 9.98 |
| F006c | 5.92 | 8.59 | -1.14 | 3.896 | 2.029 | 1.486 | 5.734 | 7.959 | 10.427 | 9.827 |
| H1 | 7.188 | 10.538 | -1.156 | 4.433 | 3.863 | 2.905 | 5.837 | 10.267 | 11.142 | 11.756 |
| H5 | 6.654 | 9.878 | -3.45 | 4.764 | 3.304 | 1.657 | 6.223 | 9.226 | 11.35 | 9.974 |


## Päätös

- F002:n MAE oli pienin kummallakin jaksolla. Myöhemmässä vertailussa 31 väärällä hälytyksellä F002 löysi 54 kallista tuntia ja F006a 53. Suoralla 15 sentin rajalla F006a löysi 76 ja F002 vain 66, mutta vääriä hälytyksiä oli vastaavasti 51 ja 40. Yhden osuman erosta ei voi päätellä paremmuutta.
- Vastaesimerkki on lokakuun F006b, joka löysi 16 tuntia F002:n 11:tä vastaan samalla budjetilla. Myöhemmällä jaksolla järjestys vaihtui. F002:n lokakuussa valittu raja aiheutti myöhemmin 90 väärää hälytystä 624 mahdollisesta eli 14,4 %. Tavoite oli 5 %. Yksikään siirretty raja ei pysynyt budjetissaan.
- H002:n osuma sunnuntaihin ei yleistynyt. Lokakuussa F002:n kanssa erimielisistä kallista hintaa puoltaneista naapureista suuremman etäisyyseron puolisko osui vain 1/10 kertaa ja pienemmän 2/10 kertaa. Marras–joulukuun lupaava ero ei siis toistunut.
- Säilytä F002 vertailuehdokkaana. Ei uusia tuotantohälytyksiä eikä automaattista hintakorjausta. F008:ssa tutki ryhmien poistoa samalla otoksella. Varmista ennen käyttöönottoa eri viikonpäivien lähtöaineisto, kokonaan uusi arviojakso ja Jetsonin suorituskyky. Tässä ei mitattu Jetsonia.
