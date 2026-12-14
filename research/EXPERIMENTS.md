# Koeloki

## Toteutettu

- H001. Jäädytetty [opas ja esimerkkihaku](hilbert/README.md) kuvaavat tilannetta ennen tuloksen avaamista. Jälkiarvio pidetään erillään syötteestä. 10.11.2026 klo 19 arvio 37, toteuma 40,5393 ja virhe +3,5393 snt/kWh. Toinen alustava tapaus 16.11. klo 12 arvio 2, toteuma 5,8505 ja virhe +3,8505. Näistä kahdesta tapauksesta ei johdeta yleistä korjauskerrointa.
- [F001](features/README.md). Ruotsin kuormituksen arvio yhdellä kevyellä matriisiratkaisulla. Vuorokauden sääennusteella 1 359 MW MAE.
- [F001 · hintavaikutus](features/F001/README.md) (valmis). 906 tuntia, MAE 5,72 → 5,84 snt/kWh. Ei tuotantoon. Vertaa F002:een samalla otoksella.
- [F002 · Ruotsin lämpötilat](features/F002/README.md) (valmis). MAE 5,718 → 5,592. D+1–5 parani 9,3 %, D+6–7 heikkeni 7,1 %. Säilytä ehdokkaana. Ei tuotantoon.
- [F004a · Ruotsin ydinvoima](features/F004/README.md) (valmis). Viimeisen tuotantotason jatkaminen, MAE 5,718 → 5,739. Ei tuotantoon. F004b odottaa varmennettua seisokkiaineistoa.
- [F005 · Suomen kulutus](features/F005/README.md) (valmis). MAE 5,718 → 5,686. Hyöty hävisi ilman yhtä ajoa, ≥15 sentin osumat 63 → 57. Ei tuotantoon.
- [F006a–c · Ruotsin yhdistelmät](features/F006/README.md) (valmis). Mikään ei voittanut F002:n koko otoksen MAE:ta. F006a pienensi huippuvirhettä ja lisäsi vääriä hälytyksiä. Ei tuotantoon.
- [F007 · Hälytysrajat](features/F007/README.md) (valmis torstailähdöillä). F002 sai pienimmän MAE:n kummallakin jaksolla. Siirretyt rajat ylittivät budjetit. Ei tuotantoon.
- [F008 · Ruotsin muuttujaryhmien poistot](features/F008/README.md) (valmis). F008a voitti viidellä viikolla kahdeksasta, mutta etu hävisi poistamalla 26.11. lähtö. F002 säilyy vertailutasona.
- [F010 · Hintaparvien erottuvuus](features/F010/README.md) (valmis). F006a löysi oikean luokan kolmen parhaan joukkoon 1 073/1 336 kertaa. Testaa laajennustarvetta epävarmuuden mittarina.
- [F011 · XGBoostin virheväli](features/F011/README.md) (valmis). 2 171 tuntia, H100 heikensi pisteytystä 0,44 %. Ei tuotantoon.
- [H002 · Hintaparvet](hilbert/H002/README.md) (valmis). Sunnuntain lähin verrokki osui hyvin, mutta yhden päivän poisto käänsi iltojen järjestyksen. Ei automaattista hintakorjausta.
- [H003 · Hintahypoteesien sokkokoe](hilbert/H003/README.md) (valmis). Lukittu arvio 18 snt/kWh alitti valitun piikin vähintään 12 sentillä. Ei tuotantoon.

## Tapaus 13.12.2026

Suomen julkaistu vuorokausihinta keskimäärin 12,81 snt/kWh. [Ennen julkaisua tallennettu ennuste](https://github.com/vividfog/nordpool-predict-fi/blob/3e7c3a16bb9b01a870f1a1a0d5cf1bbd54a2486e/deploy/prediction.json) keskimäärin 8,88. Viimeiset kuusi tuntia 17,24 vs. 9,50. Tutki, erottavatko Ruotsin tuuli, kulutus ja ydinvoima nämä tunnit halvoista Suomen verrokeista. Tapaus tunnetaan jo. Käytä sitä regressiotarkistukseen ja varaa erilliset päivät riippumattomaan arviointiin.

## Työsuunnitelma

1. **Vertailuajuri (toteutettu).** [Käyttö ja rajaukset](features/benchmark/README.md). Aluksi kuusi lukittua torstaita. Laajenna lähtöpäivien otosta ennen viikonpäivää tai ennustepituutta koskevia päätöksiä.
2. [F002](features/F002/README.md) (valmis). Kuusi lämpötilaa testattu. Varmista myöhemmin eri lähtöpäivillä.
3. [F004a](features/F004/README.md) valmis. F004b (suunniteltu). Testaa Ruotsin ennakolta tiedossa oleva ydinvoiman saatavuus. Säilytä ilmoitusten versiot.
4. [F005](features/F005/README.md) (valmis). Suomen kulutus ja lämmitystarve.
5. [F006a–c](features/F006/README.md) (valmis). Lämpötilat, eteläiset tuulipisteet ja ydinvoimatuotanto.
6. [F007](features/F007/README.md) (valmis torstailähdöillä). Uusinta eri lähtöpäivillä odottaa aineistoa.
7. [F008](features/F008/README.md) (valmis). Toista F002 ja F008a uusilla lähtöpäivillä.

## Muut avoimet kokeet

- F003. Sovita kulutus ja tuuli erikseen. Tarkista virheiden kumoutuminen.
- F009 (keskeytetty). Jetsonin ajoaika tarkistetaan mahdollisen käyttöönoton yhteydessä.
- F012 (suunniteltu). Tarkista perusvälin kattavuus ja virheen suunnat uusilla lähtöpäivillä.

Kirjaa jokaisesta kokeesta hypoteesi, aineiston aikarajat ja saatavuus, toistokomento, vertailutaso, mittarit, vastaesimerkit, päätös ja avoimet kysymykset. Säilytä myös kielteiset tulokset.
