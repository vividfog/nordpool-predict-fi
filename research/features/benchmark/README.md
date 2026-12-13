# Hintamallin A/B-vertailuajuri

Aja repositorion juuresta tuotannon Python-ympäristössä. Tarvitset muun muassa XGBoostin (3.0.5), scikit-learnin, statsmodelsin, NumPyn, pandasin sekä tuotannon apumoduulien riippuvuudet. Rajapinta-avaimia ei tarvita. Yksi lähtöhetki riittää ajopolun tarkistamiseen.

```sh
python -m unittest discover -s research/tests -v
python -m research.features.benchmark --candidate F001 --days 2026-12-10
```

Kaikki kuusi lähtöhetkeä ja myöhempi uusinta pelkästä välimuistista:

```sh
python -m research.features.benchmark --candidate F001
python -m research.features.benchmark --candidate F001 --offline
```

Jokainen ajo kouluttaa mallit uudelleen. Offline-valinta estää aineistojen lataamisen ja keskeyttää ajon, jos paikallinen kopio puuttuu. Ensimmäinen lataus vaatii yli 100 Mt levytilaa. Käytä erillistä tutkimusympäristöä. Älä käynnistä tuotannon pääohjelmaa.

Vaihda valitsimeksi `--candidate F002` [Ruotsin lämpötilakokeessa](../F002/README.md). Molemmat kokeet käyttävät samoja ennustehetkiä.

## Aineiston rajaus

[Alkuperäinen F001-raportti](../F001/README.md) yksilöi aineistot, lisenssit, kaavat ja aiemmat tulokset. [inputs.py](inputs.py) lukitsee kuusi GitHub-versiota ja arviointijakson lopun. Viikoittainen lähtöhetki on torstai klo 04 UTC. Päivä D+1 alkaa seuraavana keskiyönä Suomen aikaa. Sen ensimmäinen tunti rajataan pisteytyksestä, kun hinta oli jo kopiossa. Pisteytys päättyy 13.12.2026 klo 23 Suomen aikaa. Kuudessa ajossa on 167 + 167 + 167 + 167 + 167 + 71 tuntia.

- **stored** on alkuperäinen tallennettu ennuste.
- **A** koulutetaan kopion Suomen piirteillä käyttäen repositorion asemamallia .env.local.template.
- **B** saa lisäksi kokeen omat sarakkeet. F001 lisää Ruotsin kulutuksen ja maatuulivoiman erotuksen. Historiassa on toteumia ja ennustejaksolla säästä arvioituja arvoja. Lähteen myöhempiä korjauksia ei voida poissulkea.

[runner.py](runner.py) kutsuu tuotannon train_model-funktiota erikseen A:lle ja B:lle kullakin lähtöhetkellä. Malli pysyy muistissa koko viikon ennustamisen ajan. Ajuri käyttää booster_predict-funktiota ja compute_spike_risk_hours-laskentaa historiallisella now-arvolla. Skaalauksen kertolasku ja pyöristys on toistettu ajurissa, sillä tuotannon scale_predicted_prices käyttää nykyhetkeä. Tarkista vastaavuus util/scaler.py:n muuttuessa. Tuuli- ja volatiliteettimalleja ei kouluteta uudelleen. Suomen syötteet luetaan valmiista kopiosta.

## Tulokset

Jokainen ajo saa oman hakemiston polkuun research/.cache/benchmark/KOE/AJOAIKA/. Aikaleima on UTC. Jokaisesta valmistuneesta lähtöhetkestä tallennetaan paikallinen tuntikohtainen CSV sekä päivitetty summary.json. Kenttä complete kertoo, valmistuivatko kaikki valitut ajot. Keskeytyksen jälkeen puuttuvat lähtöpäivät voi ajaa erikseen --days-valinnalla. Eri ajokansioiden tuloksia ei yhdistetä automaattisesti.

- CSV sisältää toteuman, alkuperäisen ennusteen, molemmat raakaversiot ja skaalatut ennusteet, koulutusrivien ja puiden määrät sekä ennustepäivän.
- JSON sisältää MAE:n, RMSE:n, suunnatun virheen (ennuste − toteuma) ja rajojen ≥15 sekä ≥25 osumat, väärät hälytykset ja kalliiden tuntien MAE:n. Hinnat ovat snt/kWh. Vertaa A:ta ja B:tä samoilla tunneilla. Tuotannon koulutuslokin sisäiset testiluvut eivät mittaa näitä tulevia tunteja.
- origins sisältää ajokohtaiset mittarit ja kuluneet sekunnit, lead päiväkohtaiset ja all koko otoksen. Kesto sisältää myös lisäpiirteiden valmistelun. Älä päättele siitä Jetsonin nopeutta.

## Uuden kokeen lisääminen

1. Varaa tunniste [koelokista](../../EXPERIMENTS.md). Tee kokeen omaan hakemistoon funktio, jonka allekirjoitus on `candidate(issue, history, future, offline)`. Aikaleimat ovat UTC-aikaa. Kaksi jälkimmäistä aikaindeksiä sisältävät koulutus- ja ennustetunnit.
2. Palauta kaksi DataFramea alkuperäisillä indekseillä. Anna vain lisäsarakkeet samassa järjestyksessä. Vältä päällekkäisyyksiä, hintajohdannaisia ja ennustehetkeä myöhempiä syötteitä. Tarkista tiedon julkaisuhetki itse. Ajuri tarkistaa indeksit, sarakkeet ja tulevien arvojen kattavuuden.
3. Rekisteröi funktio inputs.py:n CANDIDATES-sanakirjaan. Lisää oma testi. Käytä ensin yhtä lähtöpäivää ja sen jälkeen koko sovittua otosta. Säilytä F001 muuttumattomana.
4. Muissa aineistoissa tarkista myös SNAPSHOTS, END, toteumakysely, ajokellonaika ja tunnettu hintaraja. Nykyiset kuusi torstaita eivät riitä erottamaan viikonpäivää ennustepituudesta.

## Käyttöönoton tarkistus 13.12.2026

Täysi A/B-uusinta 10.12.2026 lähtöhetkelle XGBoost CPU 3.0.5:llä käytti 31 491 koulutusriviä ja 71 pisteytettävää tuntia. A valitsi 11 654 ja B 11 653 puuta. MAE oli tallennetulla ennusteella 3,8904, A:lla 3,9837 ja B:llä 4,4543 snt/kWh. Sunnuntain 13.12. keskihinnat olivat samassa järjestyksessä 9,85, 9,71 ja 8,95, toteuma 12,81. Luvut toistivat aiemman kokeen raportin tarkkuudella.

Kaikkien kuuden lähtöhetken tiedonhaku ja raportointi tarkistettiin lisäksi tilapäisesti kahdeksaan puuhun rajatulla testillä. Tallennetun ennusteen MAE oli 5,6567 snt/kWh ja pisteytettäviä tunteja 906. Viittä muuta A/B-paria ei tässä tarkistuksessa koulutettu täydellä puumäärällä.
