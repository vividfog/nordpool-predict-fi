# F001 · Ruotsin kuormitus Suomen hintamallissa

**Päätös 13.12.2026.** Pidä nykyinen tuotantomalli. Yksi uusi muuttuja, Ruotsin kulutus vähennettynä maatuulivoimalla, kasvatti Suomen hinnan keskimääräisen absoluuttisen virheen 5,72:sta 5,84 senttiin/kWh. Vähintään 25 sentin tunneista kumpikin malli löysi vain 12/78.

[Apumallin koe](../README.md) mittaa megawatteja. Tämä jatkokoe mittaa hintavirhettä. Alla ovat aiemman ajon säilyneet koontitulokset. Tuntikohtaisia tulostiedostoja ja tilapäistä ajoskriptiä ei säilynyt. Tarkistusohjelma tarkistaa koontien keskinäisen johdonmukaisuuden. [Pysyvä vertailuajuri](../benchmark/README.md) on rakennettu jälkikäteen alla olevan reseptin mukaan. Alkuperäiset tulokset on säilytetty ennallaan.

## Mitä verrattiin?

- **Jetson** on tietokantaan tallennettu ennuste. Se täsmäsi jokaisen kuuden version deploy/prediction.json-tiedostoon liukulukutarkkuudella.
- **A** on suorittimella uudelleen koulutettu 90 muuttujan perusmalli. Sen keskimääräinen absoluuttinen ero Jetsonin ennusteesta oli 0,4051 snt/kWh. Alkuperäisen Jetsonin ympäristöä ei ollut käytössä.
- **B** on sama ajopolku 91 muuttujalla. Lisäsarake on SE_LoadMinusWindMW. Vertaa B:tä A:han, jolloin laite ja aineistorajaus pysyvät samoina. Sarakkeen lisääminen voi muuttaa myös puiden satunnaisotantaa.

## Tulokset ennustepäivittäin

MAE ja RMSE ovat senttejä/kWh. D+N on ajopäivää seuraava N:s Suomen kalenteripäivä. Muutos on B:n MAE miinus A:n MAE. Negatiivinen on parempi.

| Päivä | Tunteja | Jetson MAE | A MAE | B MAE | Muutos | A RMSE | B RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|
| D+1 | 138 | 3,952 | 4,104 | 3,696 | −0,408 | 5,377 | 5,128 |
| D+2 | 144 | 1,996 | 2,212 | 1,988 | −0,224 | 2,784 | 2,573 |
| D+3 | 144 | 2,242 | 2,247 | 2,328 | +0,081 | 3,068 | 3,391 |
| D+4 | 120 | 5,992 | 5,943 | 5,545 | −0,398 | 8,032 | 7,624 |
| D+5 | 120 | 8,496 | 8,397 | 7,616 | −0,781 | 10,987 | 10,541 |
| D+6 | 120 | 9,986 | 10,115 | 11,109 | +0,994 | 12,394 | 12,892 |
| D+7 | 120 | 8,605 | 8,645 | 10,399 | +1,754 | 11,063 | 12,481 |
| Kaikki | 906 | 5,6567 | 5,7178 | 5,8410 | +0,1232 | 8,2595 | 8,4820 |

D+1–2 parani 3,138 → 2,824 (282 tuntia), mutta B voitti vain kolmessa ajossa kuudesta. D+1–5 parani 4,398 → 4,070 (666 tuntia). D+6–7 heikkeni 9,380 → 10,754 (240 tuntia). Pidemmän ennakon heikkeneminen näkyi neljässä viidestä täydestä ajosta.

B voitti 18 päivänä 38:sta. Keskimääräinen ennuste − toteuma oli A:lla −1,6708 ja B:llä −1,2641. Ennen tuuliskaalausta MAE oli A:lla 5,7009 ja B:llä 5,8183. Skaalaus ei selitä paremmuusjärjestystä.

## Ajot ja täsmälliset aineistoversiot

Kunkin rivin linkki osoittaa ajon omaan data/dump.csv-tiedostoon. Kaikki ajot ovat torstailta. Siten D+1 on aina perjantai ja D+7 aina torstai. Viikonpäivän vaikutusta ei voi erottaa ennustepituudesta tässä otoksessa.

| Ajo | Tunteja | Jetson MAE | A MAE | B MAE | Koulutusrivejä |
|---|---:|---:|---:|---:|---:|
| [05.11.2026](https://github.com/vividfog/nordpool-predict-fi/blob/1220e3685ddc500bff1ee66ad3612b881ae09c40/data/dump.csv) | 167 | 6,832 | 6,728 | 7,922 | 30651 |
| [12.11.2026](https://github.com/vividfog/nordpool-predict-fi/blob/f88279c6880c8aeb0690ad0f7e4e0251f659ecb3/data/dump.csv) | 167 | 6,851 | 6,903 | 7,338 | 30819 |
| [19.11.2026](https://github.com/vividfog/nordpool-predict-fi/blob/5aab8dce750a46344033cbbf9d6f1746fb670aef/data/dump.csv) | 167 | 6,160 | 6,251 | 4,818 | 30987 |
| [26.11.2026](https://github.com/vividfog/nordpool-predict-fi/blob/50ed42bd22676100062571c5c48ed83bf643c461/data/dump.csv) | 167 | 4,858 | 4,925 | 4,851 | 31155 |
| [03.12.2026](https://github.com/vividfog/nordpool-predict-fi/blob/e058d7a0c3ae7a6e64c19aad8de5f63a49e96145/data/dump.csv) | 167 | 4,333 | 4,519 | 4,866 | 31323 |
| [10.12.2026](https://github.com/vividfog/nordpool-predict-fi/blob/425497c36468019390ba92e1f206bb873837cdcf/data/dump.csv) | 71 | 3,890 | 3,984 | 4,454 | 31491 |

## Piikit

Osuma edellyttää, että toteuma ja ennuste ylittävät tai saavuttavat saman rajan samalla tunnilla. MAE lasketaan kaikilta rajan saavuttaneilta toteumatunneilta. Väärä hälytys tarkoittaa ennustettua ylitystä toteuman jäädessä alle rajan.

| Raja | Toteumia | A osumat | B osumat | A väärät | B väärät | A MAE | B MAE |
|---|---:|---:|---:|---:|---:|---:|---:|
| ≥15 | 233 | 63 | 71 | 43 | 51 | 12,416 | 12,140 |
| ≥25 | 78 | 12 | 12 | 4 | 4 | 17,662 | 17,887 |

### Kaksi vastaesimerkkiä

- **19.11. D+7.** Apumallin päiväkeskiarvo oli 8 473 MW, toteuma 16 841 MW. Suomen hinta oli 17,92. Jetson arvioi 6,95, A 6,59 ja B 4,19. Suuri virhe Ruotsin syötteessä osui yhteen entistä pahemman aliarvion kanssa.
- **13.12. D+3.** Toteuma oli 12,81, Jetson 9,85, A 9,71 ja B 8,95. Klo 18–24 vastaavat luvut olivat 17,24 / 9,42 / 9,25 / 7,89. Tämä on 10.12. tehty ajo. [Koelokin](../../EXPERIMENTS.md) 8,88 on 12.12. tehty uudempi ennuste samalle päivälle.

## Uusinnan resepti

1. Käytä [koodiversiota 5913021](https://github.com/vividfog/nordpool-predict-fi/tree/59130218b868c32d6d69a39a32bd2f9585a2f965), XGBoost CPU 3.0.5 ja yhtä säiettä per malli. Lue asemien järjestys .env.local.template-tiedostosta. Käytä kopioiden valmiita Suomen piirteitä. Älä päivitä niitä nykyisistä rajapinnoista.
2. Aseta ajoksi 04 UTC ja koulutusrajaksi saman päivän 22 UTC eli seuraavan päivän klo 00 Suomessa näillä päivämäärillä. Kouluta vain rajaa aiemmilla hinnoilla. Käytä util/features_pricing.py:n add_time UTC-ajassa, add_temp ja cols. Täytä ydinvoima ja tuontikapasiteetti eteenpäin koulutuksessa. Noudata nordpool_predict_fi.py:n required_columns-rajausta.
3. B:n koulutukseen liitä [Energy-Chartsin](https://api.energy-charts.info/) Ruotsin tuntikeskiarvo load − wind_onshore kuten [F001:ssä](../sources.py). Käytä havaintoja vain ennen ajoa edeltävän päivän klo 00 UTC. Jätä sen jälkeinen koulutussarake puuttuvaksi. Sovita [Ridge](../run.py) samalla rajalla, samoissa kuudessa pisteessä. Koulutuksessa käytettiin toteumia ja ennustamisessa arvioita. Tämä jakaumaero voi heikentää B:tä. Vanhojen toteumien mahdollisia jälkikorjauksia ei pystytty sulkemaan pois.
4. Muodosta B:n tuleva sarake yhdestä edellisen päivän klo 18 UTC [Open-Meteo Single Runs](https://open-meteo.com/en/docs/single-runs-api) -ajosta. Parametrit ovat models=gfs_global, hourly=temperature_2m,wind_speed_100m, wind_speed_unit=ms, forecast_days=10 ja run=YYYY-MM-DDT18:00. Käytä samoja pisteitä ja sarakejärjestystä kuin koulutuksessa.
5. Tee A ja B erikseen jokaiselle lähtöhetkelle. Rajaa koulutushinnat kvantiileihin 0,0008 ja 0,9995. Noudata util/train_xgb.py:n parametreja ja 90/10-jakoa siemenellä 42 vain puumäärän valintaan. Sovita koko koulutusjoukkoon uudelleen täsmälleen best_iteration puuta. Ennusta muistissa yhdellä mallilla kaikki 168 tuntia. Käytä util/spike_risk.py:n compute_spike_risk_hours-funktiota historiallisella now-arvolla. Kerro valitut hinnat wind_multiplier-arvolla ja pyöristä ne kahteen desimaaliin kuten util/scaler.py.
6. Liitä [Sähkötin](https://sahkotin.fi/prices?vat&start=2026-11-05T22:00:00Z&end=2026-12-13T23:00:00Z) vasta pisteytyksessä. Jaa verollinen value kymmenellä. Rajaa Suomen päiviin 6.11.–13.12.2026. Ensimmäinen klo 00 oli jo jokaisessa kopiossa hinnoiteltu. Poista se kummankin mallin pisteytyksestä. Viisi kertaa 167 ja viimeiset 71 tuntia antavat 906 yhteistä tuntia.
7. Tarkista taulukot repositorion juuresta komennolla `python -m unittest discover -s research/tests -v`. MAE painotetaan tuntimäärillä. RMSE yhdistetään neliövirheistä.

## Erillinen jälkianalyysi

Vuoden 2026 alussa jäädytetyllä mallilla ja jälkikäteen päivitetyillä Suomen piirteillä saatiin 7 318 tunnin ja kahden siemenen keskimääräiseksi MAE:ksi 3,39 (A), 3,03 (B toteutuneella Ruotsin tiedolla), 3,14 (24 h sääennuste) ja 3,58 (168 h). Toteumatieto on tarkoituksellinen vertailu tiedon arvolle. Näitä lukuja ei yhdistetä kuuden ajon tuloksiin.

## Seuraava päätös

F002:ssa kokeile ensin samoista kuudesta pisteestä pelkkiä lämpötiloja suoraan hintamallissa. Eristä muutos jättämällä kaikki muut sarakkeet ennalleen. Käytä lisää lähtöpäiviä eri viikonpäiviltä ennen ennustepituuskohtaista päätöstä. Vertaa samoilla tunneilla myös piikkien osumia ja vääriä hälytyksiä.
