# Ensimmäinen koe 7.12.2026

Lähde: `vividfog/nordpool-predict-fi`, päähaaran commit
`5d616945417c5220daaf420a99cbfbdd407d1213`. `data/dump.sql` sisältää
34 560 riviä ajalta 1.1.2023–10.12.2026 UTC ja 34 391 toteutunutta hintaa.
Dumpin SHA-256 ja täsmällinen koekomento ovat [tulos-JSONissa](diagnostic_metrics.json).

Varsinaista arkistokantaa tai sen sisältödumppia ei löytynyt tarkastetuista
GitHub-lähteistä. Päähaara sisältää `util/archive.py`-koodin ja arkiston
bootstrap-skeeman, mutta `.gitignore` sulkee pois `.db`-tiedostot ja snapshotit.
Päähaarassa, julkaisuissa ja Actions-artifakteissa ei ollut arkistoaineistoa;
myöskään käyttäjän `np-prediction`-repositorion tiedostopuussa ei ollut arkistoa.

## Historiallisten vastaavuuksien diagnostiikka

Aikaväli 1.10.–3.12.2026 UTC, 1 535 hintahavaintoa (yksi tunti ilman toteumaa).
Kullekin tunnille haettiin vain saman Helsingin kellotunnin aiemmat havainnot;
leikkaushetki oli 24 tuntia ennen kohdetuntia. Tulevia rivejä ei käytetty
skaalauksessa eikä naapureina. Kyselyn ja historian olosuhteet ovat kuitenkin
**uusimman dumpin arvoja, eivät alkuperäisiä sääennusteita**. Tulos ei mittaa
aidon ennusteen taitoa eikä vertaa tuotannon XGBoostia naapurimalliin.

| Mittari | Kaikki tunnit | Kello 19 |
|---|---:|---:|
| Havaintoja | 1 535 | 64 |
| Hintojen naapurimediaanin MAE, snt/kWh | 4,35 | 5,38 |
| 10.–90. prosenttipistevälin toteutunut kattavuus | 81,6 % | 81,3 % |
| Keskimääräinen välin leveys, snt/kWh | 11,86 | 16,66 |
| Toteuma ylärajan yläpuolella | 16,5 % | 15,6 % |
| Toteuma alarajan alapuolella | 1,9 % | 3,1 % |

**Piikkejä tämä ensimmäinen geometria ei ratkaissut.** Koko jakson kattavuus
peittää epäsymmetrisen virheen: yläpuolisia ohituksia on liikaa. Esimerkiksi
2.11.2026 kello 17 Suomen aikaa toteuma oli 50,76 snt/kWh, naapureiden
mediaani 12,66 ja yläraja 22,21. Sama puute näkyy useassa saman päivän tunnissa.
Tämä on olennainen jatkokokeen kohde, ei peruste ottaa prototyyppiä tuotantoon.

## Esimerkkihaku

Kohde: 10.12.2026 kello 19 Suomen aikaa. Leikkaushetki: 7.12.2026 kello 03.
Saatavilla oli 1 433 aiempaa saman kellotunnin hintaa, joista valittiin 40
naapuria 88 koordinaatin perusteella. Naapurihinnoista saatiin mediaani
17,18 snt/kWh ja alustava hintaväli 6,77–25,16 snt/kWh.
Tämäkin on diagnostiikkatilan tulos, ei arkistoennusteiden virhekorjaus.

| Lähin historiallinen tilanne, Suomen aikaa | Toteuma, snt/kWh | Etäisyys |
|---|---:|---:|
| 11.12.2025 19:00 | 7.53 | 0.304 |
| 20.11.2025 19:00 | 20.44 | 0.314 |
| 04.12.2025 19:00 | 17.11 | 0.370 |
| 14.12.2023 19:00 | 17.91 | 0.373 |
| 26.10.2023 19:00 | 9.43 | 0.377 |

Kaikki naapurit ja etäisyyksien ryhmäkohtainen selitys löytyvät
[esimerkkivastauksesta](example_query.json).

## Tarkastukset

- 37 testiä läpäisi: protomoottori, arkistokäsittely ja SQL-apurit yhdessä.
- Ruff-tarkastus läpäisi uusille Python-tiedostoille.
- CLI:n yksittäishaku, koko tulevan jakson haku, toteumien päivitys ja tyhjän
  testijakson raportointi suoritettiin oikealla dumpilla.
- Koko olemassa oleva Python-testijoukko yritettiin: 49 testiä läpäisi, mutta
  12 testitiedoston keruu estyi ympäristöstä puuttuvien riippuvuuksien takia
  (`requests`, `requests_mock`, `openai`, `umap`, `xgboost`). Tämä ajo tehtiin
  ennen kolmen viimeisen protomoottoritestin lisäämistä.
- Aitoa arkistoennusteiden tarkkuuskoetta ei voitu suorittaa ilman arkistodataa.
  Arkistotilan liitokset ja vuotosuojaukset testattiin synteettisillä SQLite-kannoilla.
