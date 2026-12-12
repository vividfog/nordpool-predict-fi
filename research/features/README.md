# F001 · Ruotsin kulutus vähennettynä maatuulivoimalla

Tavoite on arvioida, paljonko Ruotsin kuormasta jää katettavaksi muilla lähteillä. Suure ei ilmaise vientikykyä. Ydinvoima, vesivoima, alueiden pullonkaulat ja muut siirrot voivat muuttaa tilannetta ratkaisevasti.

## Aineisto ja menetelmä

- [Fraunhofer ISE, Energy-Charts](https://api.energy-charts.info/) (CC BY 4.0). Ruotsin public_power, 1.1.2023–11.12.2026 palvelun päivämäärillä. Tuntikeskiarvo saatavilla olevista tehoista, kohde load − wind_onshore. Puuttuvat tunnit poistetaan. Alkuperäisen kokeen täydellisyystarkistus sisältää myös nuclear-sarakkeen, jota malli ei käytä selittäjänä.
- [Open-Meteo](https://open-meteo.com/) (CC BY 4.0), GFS Global. Lämpötila 2 m (°C) ja tuuli 100 m (m/s) kuudessa Ruotsin pisteessä. Koordinaatit ovat [kerääjässä](sources.py). Noudata [maksuttoman API:n käyttöehtoja](https://open-meteo.com/en/terms). Tarkoitettu ei-kaupalliseen tutkimukseen.
- [Yhdistetty lyhyiden ennusteiden historia](https://open-meteo.com/en/docs/historical-forecast-api) koulutukseen ja vertailuun. [Previous Runs](https://open-meteo.com/en/docs/previous-runs-api) testiin 24 ja 168 tunnin etäisyyksillä. Ne eivät vastaa yhdellä huutokauppaa edeltävällä hetkellä tehtyä koko päivän ennustetta. Vuoden 2023 pitkien tuuliennusteiden kattavuutta ei oleteta.
- UTC-liitos, Tukholman paikallinen tunti, viikonloppu ja kuukausi. Koulutus ennen 1.1.2026 00 UTC, 26 304 tuntia. Kaikki testit samoilla 8 278 tunnilla. Aikarajojen ja puuttuvien havaintojen vuoksi testijoukko ei sisällä kaikkia kalenteritunteja.
- Kalenterivertailu käyttää koulutusjoukon tunti-, viikonloppu- ja kuukausiyhdistelmän keskiarvoa. Ridge käyttää 85 saraketta. Vakio, 48 tuntityyppiä, 12 kuukautta, kuusi lämpötilaa ja tuulta sekä niiden muunnokset max(12−T, 0) ja clip((v−3)/10, 0, 1)². Rangaistus 2 myös vakiolle. Kertoimet sovitetaan kerran.

## Toistettu tulos

| Syöte | MAE MW | Pearson r | Hälytyksiä | Osumia / 734 |
|---|---:|---:|---:|---:|
| Kalenteri | 2542,76 | 0,6393 | 0 | 0 |
| Lyhyt sääennuste | 1322,80 | 0,9208 | 682 | 579 |
| 24 h | 1359,06 | 0,9145 | 709 | 591 |
| 168 h | 2362,79 | 0,7116 | 718 | 441 |

Hälytysraja ≥ 16 500 MW valittiin aiemman tapaustarkastelun perusteella. Vuorokauden ennusteelta jäi huomaamatta 143 ylitystä ja vääriä hälytyksiä syntyi 118. Seitsemän vuorokauden MAE parani kalenterista vain noin 7 %. Kynnys on tutkiva, eikä sen perusteella voi vielä tehdä hintakorjausta. Viereiset tunnit voivat kuulua samaan tapahtumaan.

Arvioi seuraavaksi Suomen hinnan lisäarvo erikseen ja pidä koulutusrivien apuennusteet ajallisesti erillään niiden toteumista. Tuotantoajon nopeutta ei ole mitattu Jetsonilla.

## Jatkokoe Suomen hinnalla

[Kuuden XGBoost-ajon tulokset ja aineistoversiot](F001/README.md) osoittavat, miten apumallin lisääminen vaikutti hintavirheeseen.
