# F004 · Ruotsin ydinvoima

**F004a** tutkii Ruotsin toteutuneen ydinvoimatuotannon viimeisen tason käyttöä hintamallissa. **F004b** on avoin tutkimuskysymys laitosten ilmoitetusta käytettävyydestä ennustehetkellä. Tuotanto voi jäädä alle käytettävissä olevan kapasiteetin. Viimeisen mittauksen jatkaminen ei huomioi tulevia huoltoja tai käynnistyksiä.

## Aineisto ja rajaus

- [F001:n kuusi tietokantaversiota](../F001/README.md) ja [vertailuajurin](../benchmark/README.md) yhteiset 906 tuntia. Lähtöhetki torstaina klo 04 UTC. Kaikki lähtöpäivät ovat samaa viikonpäivää.
- [Fraunhofer ISE, Energy-Charts](https://api.energy-charts.info/) (CC BY 4.0), public_power, country=se, nuclear, tuntikeskiarvo MW. Sama paikallinen historia kuin F001:ssä, 1.1.2023–11.12.2026. Ajoa edeltävän UTC-päivän viimeistä mittausta jatketaan sekä lähtöpäivän koulutusriveille että koko ennustejaksolle. Viimeisen tunnin alkuleima on normaalisti viisi tuntia ennen lähtöä. Yli kolmen tunnin ero viimeisen alkuleiman ja UTC-keskiyön välillä keskeyttää ajon.
- Julkaisuviivettä ja jälkikorjauksia ei voi todentaa historiallisesta toteumasarjasta. Ajuri testaa mittauksiin perustuvaa arviota. Se ei rekonstruoi alkuperäistä ilmoitusarkistoa.
- A on [F002:ssa](../F002/README.md) koulutettu 90 sarakkeen perusmalli samoilta tunneilta. Sen ennusteet käytettiin uudelleen. B koulutettiin kullekin lähtöhetkelle erikseen yhdellä lisäsarakkeella SE_NuclearMW. F001:n ja F002:n muuttujat eivät ole B:ssä. CPU, XGBoost 3.0.5, siemen 42, tuotannon puumäärän valinta ja täysi uudelleensovitus, yksi säie mallia kohti.
- Erillisessä jälkianalyysissä B:lle annettiin tulevien tuntien toteutunut tuotanto. Vertaa vain ensimmäisiä viittä kokonaista ajoa (835 tuntia). Tätä tietoa ei saa käyttää ennakossa. Toteutunut tuotanto ei ole täydellinen mitta laitosten käytettävyydestä.
- Herkkyyskokeessa sama malli arvioi hinnan eri oletustehoilla muiden syötteiden pysyessä samoina. Skaalaus laskettiin joka vaihtoehdolle uudelleen. Tulos mittaa mallin reaktiota, ei markkinan syyvaikutusta.

## Toisto

Aja repositorion juuresta tuotannon Python-ympäristössä. Ensimmäinen komento kouluttaa sekä A:n että B:n. Toinen kouluttaa vain B:n yhdelle ajolle ja tuottaa myös erilliset jälkianalyysisarakkeet. Voit lisätä --offline, kun aineistot ovat välimuistissa.

```sh
OMP_NUM_THREADS=1 python -m research.features.benchmark --candidate F004a
OMP_NUM_THREADS=1 python -m research.features.F004.sensitivity 2026-12-10
python -m unittest discover -s research/tests -v
```

## Ennen F004b:tä

[Svenska kraftnätin viikkokatsaus](https://www.svk.se/om-kraftsystemet/kraftsystemdata/information-fran-driften/) kertoi 7.12.2026, että Ringhals 3:n paluuta odotettiin 28.12. ja Ringhals 4:n 14.12. Linkin sisältö päivittyy. Katsaus ohjaa NUCS-palveluun. [NUCS-rajapinta](https://www.nucs.net/nucs/web-api-docs/web-api-di-2-9-planned-unavailability-of-generation-units-151a.html) tukee ilmoitusajan suodatusta ja dokumenttiversioita. Käyttö edellyttää tunnistetta. Maksuttoman historian kattavuus vuodesta 2023 ja Ruotsin yksikkökohtaiset versiot ovat vielä vahvistamatta.

Hae suunnitellut ja odottamattomat tapahtumat, revisiot ja peruutukset. Säilytä sekä julkaisuhetki että toimitustunnit. Varmista julkaisuaika erikseen ennen kuin käytät lähetysaikaa sen korvikkeena. Valitse per ilmoitus viimeinen lähtöhetkellä saatavilla ollut versio, ratkaise päällekkäisyydet yksiköittäin ja tarkista tiedon kattavuus ennen oletusta täydestä tehosta. Vertaa F004a:han samoilla tunneilla.

## Tulokset 13.12.2026

**F004a valmis.** Pidä tuotanto ennallaan. Viimeisen tehon jatkaminen pienensi suuria aliarvioita mutta lisäsi virhettä halvoilla tunneilla. Havainto ei vahvista, että tarkempi seisokkikalenteri ratkaisisi piikit.

| Ennakko | Tunnit | A MAE | B MAE | A RMSE | B RMSE |
|---|---:|---:|---:|---:|---:|
| D+1 | 138 | 4,104 | 4,541 | 5,377 | 5,787 |
| D+2 | 144 | 2,212 | 2,316 | 2,784 | 3,019 |
| D+3 | 144 | 2,247 | 2,294 | 3,068 | 3,135 |
| D+4 | 120 | 5,943 | 6,166 | 8,032 | 8,176 |
| D+5 | 120 | 8,397 | 8,335 | 10,987 | 10,917 |
| D+6 | 120 | 10,115 | 9,685 | 12,394 | 11,964 |
| D+7 | 120 | 8,645 | 8,389 | 11,063 | 10,410 |
| Kaikki | 906 | 5,7178 | 5,7389 | 8,2595 | 8,1277 |

Virheet ovat snt/kWh. Ennuste − toteuma keskimäärin −1,671 → −1,213. B voitti 19 päivänä 38:sta. Toteutuneen kalleimman 3 h jakson keskihinnan MAE oli 8,472 → 8,266 ja 6 h jakson 8,403 → 8,152 (32 kokonaista päivää).

| Ajo | Jatkettu MW | A MAE | B MAE | Jälkikäteen tiedetyllä tuotannolla MAE |
|---|---:|---:|---:|---:|
| 5.11. | 3639 | 6,728 | 6,714 | 6,720 |
| 12.11. | 3655 | 6,903 | 6,916 | 6,726 |
| 19.11. | 2692 | 6,252 | 6,470 | 5,741 |
| 26.11. | 4725 | 4,925 | 4,766 | 4,843 |
| 3.12. | 3665 | 4,519 | 4,612 | 4,418 |
| 10.12. | 4498 | 3,984 | 3,896 | ei kattavaa toteumaa |

**Piikit, 906 tuntia.** Vähintään 15 snt/kWh tunneilla (233) osumat kasvoivat 63 → 77, väärät hälytykset 43 → 52 ja MAE pieneni 12,416 → 11,713. Vähintään 25 sentin tunneilla (78) osumia oli molemmilla 12, vääriä hälytyksiä 4 → 7 ja MAE 17,662 → 16,360. Alle 15 sentin tunneilla MAE kasvoi 3,399 → 3,671.

**Jälkianalyysi, samat 835 tuntia joka sarakkeessa.** Mitä tapahtui, kun vain B:n tuleva tuotantosarake korvattiin toteumalla?

| Hintaluokka | Tunnit | A MAE | B MAE | B toteumalla MAE |
|---|---:|---:|---:|---:|
| Kaikki | 835 | 5,865 | 5,896 | 5,690 |
| Alle 15 | 624 | 3,487 | 3,775 | 3,016 |
| Vähintään 15 | 211 | 12,900 | 12,168 | 13,596 |
| Vähintään 25 | 78 | 17,662 | 16,360 | 18,525 |

Parempi tieto tuotannosta auttoi tässä otoksessa edullisilla tunneilla. Kalliiden tuntien virhe kasvoi. Esimerkiksi 19.11. ajossa toteutuneen tuotannon keskiarvo oli 4 394 MW. Liian pienen 2 692 MW oletuksen aiheuttama hinnankorotus voi joskus kompensoida muun mallin aliarviota.

**Sunnuntai 13.12., ennuste 10.12.** Toteuma oli 12,81 ja klo 18–24 keskihinta 17,24. A ennusti 9,71 ja 9,25. B ennusti 10,19 ja 9,36. Samalle illalle B:n eri oletuksilla saatiin seuraavat hinnat.

| Ruotsin ydinvoima MW | 2500 | 3500 | 4500 | 5500 | 6500 |
|---|---:|---:|---:|---:|---:|
| B klo 18–24 | 11,28 | 10,11 | 9,36 | 8,61 | 8,30 |

Yksikään testattu taso ei selittänyt koko iltavirhettä mallissa. Seuraava itsenäinen koe on F005. Arvioi F004b erikseen, kun ilmoitusten versiohistoria on saatavilla.
