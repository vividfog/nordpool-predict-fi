# Tuntikohtainen Hilbert-avaruuden protomoottori

Jokainen Helsingin kellotunti käsitellään omana pistepilvenään. Aidoissa
arkistoennusteissa myös paikallisten kalenteripäivien ennustepituus erotetaan:
yhden, kahden ja kolmen päivän ennusteiden virheitä ei yhdistetä.

## Toteutus

- `util/hourly_analog.py`: lähteiden luku, geometria, naapurihaku, virhekorjaus,
  empiirinen virheväli, ajassa etenevä arviointi ja ennusteiden SQLite-kirjanpito.
- `scripts/hourly_analog.py`: komentorivi yksittäiselle tunnille, koko ennusteelle,
  takautuvalle kokeelle ja uusien toteumien kirjaamiselle.
- `tests/test_hourly_analog.py`: vuotosuojaukset, kellotunnit, ennustepituudet,
  kesäaika, arkiston liitokset ja muuttumattomien ennusteiden seuranta.
- [Ensimmäisen kokeen tulokset](RESULTS.md).

Syötteet avataan vain luku -tilassa. Moottori käyttää erillistä
`data/hourly_analog_ledger.db`-tiedostoa annettujen ennusteiden ja niiden
myöhemmin selviävien toteumien seurantaan. Tuotantoputki ei kutsu prototyyppiä.

## Geometria

Koordinaatit poimitaan lähteen oikeista sarakkeista: ydinvoima, tuulivoima,
rajasiirtokapasiteetit, asemalämpötilat ja -tuulet, Euroopan tuulet, säteily,
hydrologia sekä viikonpäivä, pyhäpäivä ja vuodenajan sini/kosini.
Dumpissa ei ole kulutusennustetta, joten sellaista ei keksitä.

Jokainen muuttuja keskitetään historiallisen mediaaninsa ympärille ja
skaalataan saman kellotunnin aiempien havaintojen kvartiilivälillä. Nollan
kvartiiliväli korvataan keskihajonnalla, ja täysin vakiolle käytetään asteikkoa 1.
Jokaisella saatavilla olevalla muuttujaryhmällä on sama kokonaispaino;
asemien suuri määrä ei siten yksin hallitse etäisyyttä. Puuttuvat arvot saavat
historian mediaanin ja oman puuttumista kuvaavan lisäkoordinaatin.

Tämä on äärellinen painotettu euklidinen eli Hilbert-avaruus. Kellonaikaa ei
käytetä jatkuvana koordinaattina: naapureiksi kelpaavat ainoastaan saman
paikallisen kellotunnin pisteet. Molemmat syksyn toistuvat kello 3:n tunnit
säilyvät erillisinä UTC-jaksoina samassa kellotuntiryhmässä.

Oletuksena haetaan 40 naapuria, vähintään 15. Painot ovat
`exp(-0.5 * (distance / median_neighbor_distance)**2)`. Hinta ei kuulu
koordinaatteihin. Vastauksessa näkyvät naapurit, niiden hinnat ja etäisyyden
jakautuminen muuttujaryhmiin. Kiinteitä painoja ja naapurimäärää ei ole viritetty.

## Kaksi aineistotilaa

**Arkistotila:** `archived_predictions` liitetään `prediction_runs`-tauluun.
Toteumat saadaan `actual_prices`-taulusta ja tarvittaessa `prediction.db`:stä.
Uusimmasta kannasta tuodaan vain hinta: sen sää- tai tuotantoarvot eivät korvaa
arkiston ennustushetken arvoja. Naapurin virhe on `toteuma - arkistoennuste`.
Nykyiseen perusennusteeseen lisätään virheiden painotettu mediaani. Alaraja ja
yläraja ovat perusennuste + virheiden painotetut 10. ja 90. prosenttipisteet.

**Diagnostiikkatila:** SQL-dumpin viimeisin tilannekuva mahdollistaa aidon
naapurihaun ja toteutuneiden hintojen jakauman, mutta sillä ei voi osoittaa
ennustetarkkuutta tai mitata tuotantomallin historiallisia ennustevirheitä.
Sen vanhat `PricePredict_cpkWh`-arvot eivät ole kelvollisia arkistoennusteita.
Diagnostiikkatila vaatii komentorivillä nimenomaisen `--diagnostic`-valinnan.

## Ajallinen käsittely

- Skaalaukset, puuttuvien imputointi ja muuttujien saatavuuden arviointi käyttävät
  vain ennustushetkellä kelpaavaa historiaa.
- Toteumaa käytetään vasta, kun toimitustunnin loppu on ohitettu. Tämä on
  tarkoituksella konservatiivisempi kuin day-ahead-hinnan todellinen saatavuus.
- Ennen ennusteen tekemistä jo julkaistut kohdehinnat suljetaan pois arkistotilassa.
  Julkaisuhetken oletus on repon mukainen edellisen Suomen kalenteripäivän kello 14.
  Kyseessä on kiinteä oletus, ei pörssin todellisten julkaisutapahtumien syöte.
- Samasta historiallisesta toimitustunnista valitaan yksi, viimeisin kelpaava
  arkistoennuste kyseisellä kalenteripäivähorisontilla. Toistuvat ajot eivät kasvata
  havaintomäärää. Sama kalenterihorisontti ei tarkoita täsmälleen samaa tuntimäärää;
  ajoajan vaikutus kannattaa tutkia aidolla arkistolla.
- Liian vähän historiaa tai liikaa puuttuvia arvoja: virheväli jätetään antamatta.
  Uuden tilanteen etäisyys raportoidaan; puuttuva historia ei muutu keksityksi varmuudeksi.

## Käyttö

Juuresta, Python-ympäristössä jossa on vähintään NumPy ja pandas:

```bash
# Palautus uuteen tiedostoon. Käsittelee myös dumpin irrallisen sqlite_sequence-poiston.
python scripts/hourly_analog.py restore --prediction-db data/local_analog.db

# Nyt saatavilla olevasta dumpista: eksplisiittinen diagnostiikka.
python scripts/hourly_analog.py query --diagnostic --prediction-db data/local_analog.db \
  --target 2026-12-10T17:00:00Z --as-of 2026-12-07T01:00:00Z \
  --output /tmp/analog-query.json

# Koko saatavilla oleva tuleva viikko; sama tuntikohtainen moottori jokaiselle riville.
python scripts/hourly_analog.py forecast --diagnostic --prediction-db data/local_analog.db \
  --as-of 2026-12-07T01:00:00Z --output /tmp/analog-forecast.json

# Kun oikea, piirteet sisältävä arkisto on saatavilla:
python scripts/hourly_analog.py forecast --archive-db data/archive.db \
  --prediction-db data/prediction.db --as-of 2026-12-07T01:00:00Z \
  --query-csv /path/to/feature_snapshot.csv --output /tmp/analog-live.json

# CSV sisältää timestampin, ennustushetken piirteet ja PricePredict_cpkWh:n.
# --as-of on oikea piirteiden syntyhetki. Jos se vastaa arkiston run_datetime-arvoa,
# query-csv voidaan jättää pois ja käyttää kyseistä arkistoajoa suoraan.

python scripts/hourly_analog.py backtest --archive-db data/archive.db \
  --prediction-db data/prediction.db --start 2026-10-01 --end 2026-12-03T23:00:00Z \
  --output /tmp/analog-real-backtest.json

# Päivittyneen prediction.db:n toteumat kiinnitetään aiemmin annettuihin ennusteisiin.
python scripts/hourly_analog.py settle --prediction-db data/prediction.db \
  --as-of 2026-12-11T12:00:00Z --output /tmp/analog-coverage.json
```

Aikaleimat ilman vyöhykettä tulkitaan UTC-ajaksi; suositus on käyttää aina
`Z`-päätettä tai eksplisiittistä UTC-siirtymää.

## Jatkuva oppiminen ja virheväli

Normaali putki arkistoi jokaisen ennusteen piirteineen `insert_snapshot`-kutsulla.
Seuraava protomoottorin ajo lukee kasvaneen arkiston ja uudet toteumat: uudet
samankaltaiset tilanteet ja niiden virheet tulevat automaattisesti naapurijoukkoon.
Kellotunnin geometriakin arvioidaan aina siihen mennessä kertyneestä historiasta.

`forecast` ja `query` tallentavat annetut ennusteet ja naapurit erilliseen
kirjanpitoon muuttumattomina. `settle` lisää toteumat ja raportoi osumat,
ylä- ja alapuoliset ohitukset, välin leveyden ja virheen erikseen kellotunnille
ja ennustepituudelle. Samalla ajohetkellä tehty uusinta on idempotentti.
CSV-kyselyn piirteiden arkistointi kuuluu edelleen normaaliin putkeen; pelkkä
ennustekirjanpito ei korvaa piirteiden arkistoa.

**Virheväli on empiirinen ja kalibroimaton** (`interval_calibrated=false`).
Se päivittyy naapurien virheistä; kirjanpidon kattavuustulokset eivät vielä
itsestään muuta prosenttipisteitä tai anna kattavuustakuuta. Kaukana historiasta
olevalle pisteelle ei ole toteutettu perustelematonta varmuutta tai mekaanista
välin levennystä. Painojen oppiminen, poikkeustilanteiden tuki ja erillinen
ajassa etenevä kalibrointi ovat seuraavia kokeita, jotka edellyttävät oikeaa arkistoa.
