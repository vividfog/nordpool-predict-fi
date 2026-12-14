# Sähkövatkaimen tutkimus

Kaksi kysymystä ohjaa työtä. Mitkä olosuhteet ovat aiemmin johtaneet tiettyyn sähkön hintaan? Mitä ennakolta saatavaa tietoa puuttuu, kun samalta näyttävät tilanteet johtavat hyvin eri hintoihin?

- [Hilbert ja olosuhdeparvet](hilbert/README.md) kuvaa sokkovertaillun tunnin, 84 koordinaattia ja hintaluokittaisen haun. [Tuntikohtainen agenttiohje](hilbert/agents.md) on jatkokokeen suunnitelma.
- [F001 ja tulokset](features/README.md) käsittelee Ruotsin kulutuksen ja maatuulituotannon erotusta. Koe käyttää maksuttomia julkisia lähteitä.
- [F001 Suomen hintamallissa](features/F001/README.md) sisältää kuuden ennusteajon vertailun.
- [F002 · Ruotsin lämpötilat](features/F002/README.md) vertailee kuutta suoraa lämpötilapiirrettä perusmalliin.
- [F004a · Ruotsin ydinvoima](features/F004/README.md) erottaa lähtöhetken tuotantotason, jälkianalyysin ja seisokkisuunnitelmat.
- [F005 · Suomen kulutus ja lämmitystarve](features/F005/README.md) mittaa kulutusarvion vaikutusta Suomen hintaan.
- [F006a–c · Ruotsin muuttujien yhdistelmät](features/F006/README.md) vertaa kolmea mallia perusmalliin ja F002:een.
- [F007 · Hälytysrajat](features/F007/README.md) (valmis torstailähdöillä). F002 sai pienimmän MAE:n kummallakin jaksolla. Siirretyt rajat ylittivät budjetit. Ei tuotantoon.
- [F008 · Ruotsin muuttujaryhmien poistot](features/F008/README.md) (valmis). F008a voitti viidellä viikolla kahdeksasta, mutta etu hävisi poistamalla 26.11. lähtö. F002 säilyy vertailutasona.
- [F010 · Hintaparvien erottuvuus](features/F010/README.md) (valmis). F006a löysi oikean luokan kolmen parhaan joukkoon 1 073/1 336 kertaa. Testaa laajennustarvetta epävarmuuden mittarina.
- [F011 · XGBoostin virheväli](features/F011/README.md) (valmis). 2 171 tuntia, H100 heikensi pisteytystä 0,44 %. Ei tuotantoon.
- [H002 · Hintaparvet](hilbert/H002/README.md) (valmis). Sunnuntain lähin verrokki osui hyvin, mutta yhden päivän poisto käänsi iltojen järjestyksen. Ei automaattista hintakorjausta.
- [H003 · Hintahypoteesien sokkokoe](hilbert/H003/README.md) (valmis). Lukittu arvio 18 snt/kWh alitti valitun piikin vähintään 12 sentillä. Ei tuotantoon.
- [Ohje tutkimuksen jatkajalle](AGENTS.md) määrittelee kansiot, kokeiden kirjaamisen ja arvioinnin.
- [Koeloki ja jatkosuunnitelma](EXPERIMENTS.md) erottaa toteutuneet kokeet avoimista hypoteeseista.

## Hintamallin vertailu

[Vertailuajuri](features/benchmark/README.md) kouluttaa hintamallit uudelleen kullekin lähtöhetkelle. Se vaatii tuotannon Python-riippuvuudet. [Työsuunnitelma](EXPERIMENTS.md#työsuunnitelma) kertoo seuraavan kokeen.

## Apumallin ajo repositorion juuresta

Python 3.11, NumPy ja pandas riittävät. Kaikkien testien ajamiseen tarvitaan myös hintamallin riippuvuudet. Testit toimivat ilman verkkoa. Ensimmäinen F001-ajo hakee historiatiedot ja seuraavat käyttävät samoja paikallisia vastauksia.

```sh
python -m unittest discover -s research/tests -v
python -m research.features.run
python -m research.features.run --offline
```

Hilbert-esimerkki edellyttää paikallista alkuperäistä SQLite-skeemaa ja esimerkkitunnin sisältävää tietokantaa. Ohjelma avaa kannan lukutilassa. Valitsin --raw tulostaa myös koordinaattierot.

```sh
python research/hilbert/toisto.py data/prediction.db --raw
```

Tuotannon pääohjelmaa ei käynnistetä. Apumallin ajo ei tarvitse ympäristömuuttujia, tunnuksia, GPU:ta eikä XGBoostia. Pidä paikallinen research/.cache pois versionhallinnasta. Välimuistin siirtäminen sivuun mahdollistaa uuden haun, jolloin palveluntarjoajien korjaukset voivat muuttaa tuloksia.
