# F011 · Auttaako Hilbert-haun säde arvioimaan XGBoostin virhettä?

14.12.2026. **Ei käyttöön tällä menetelmällä.** Laaja haku osui usein vaikeisiin tunteihin, mutta 100 muuttujan hakusäde heikensi ennustevälin pisteytystä 0,44 %. Piste-ennusteet pysyivät samoina. Mikään vaihtoehto ei saavuttanut tavoiteltua 80 prosentin kattavuutta.

## Aineisto

Lähtökoodi `e7e9ffea32ad8be7e95033e7d7ffb6589eef8c2b`. [Arkistoversiot](archive.py), [F007](../F007/README.md) ja [F010](../F010/README.md) yksilöivät Git-versiot ja aiemmat haut. Aineisto on kerätty 13.–14.12.2026. Uusien viikkokopioiden Git-aika on noin klo 06.11 Suomen aikaa torstaisin. Tarkka ennusteen valmistumisaika, jokaisen tuotantoajon malliversio ja julkaistun näkymän vastaavuus ovat varmistamatta.

- Käytä kunkin viikon omasta data/dump.csv:stä tallennettua PricePredict_cpkWh-arvoa. Toteuma on 10.12. arkiston Price_cpkWh samalta toimitustunnilta. Yksikkö on snt/kWh. Älä käytä hintaa syötteenä Hilbert-haussa. F002-tarkistuksessa käytetään aiempia erikseen kullekin lähdölle sovitettuja ennusteita. Ei uusia koulutuksia.
- Lähtö klo 06 paikallista aikaa. D+1–7 perjantaista torstaihin ilman ensimmäistä jo hinnoiteltua keskiyötä. Elokuun neljä lähtöä aloittavat kalibroinnin. Arvioinnissa 13 lähtöä 3.9.–3.12. eli 2 171 tuntia. Näistä aiemmin käyttämättömiä ovat neljä syyskuun lähtöä ja 29.10. eli 835 tuntia. Nämä ovat historiatarkistuksia. Kaikki lähdöt ovat torstaita, joten ennustepäivä määrää viikonpäivän.
- 22.10. puuttuu kaikista vertailuista. Open-Meteo ilmoitti 21.10. klo 18 UTC GFS-ajon puuttuvan. Muu sää ja Ruotsin ydinvoima [F006:n](../F006/README.md) lähteistä ja lisensseillä. Historiakorjauksia ei voi sulkea pois. Jos lumivesiennuste puuttui osaltakin viikkoa, molemmat lumivesimuuttujat saivat koko viikolla nollapainon.

## Menetelmä

Käytä [H002:n](../../hilbert/H002/README.md) geometriaa ja F010:n viiden sentin luokkia. Saman kellotunnin havaintojen hinnat ovat yli seitsemän päivää vanhoja. Jaa lähimmän pisteen hintaluokan viidennen eri päivän etäisyys lähimmän etäisyydellä. Haku on laaja, jos suhde ylittää 1,25 tai havaintoja ei ole viittä. Raja on peräisin F010:stä.

Virhevälin kalibrointi saa käyttää aiempien lähtöjen toteutuneita virheitä vain lähtöpäivää edeltäviltä toimituspäiviltä. Otos kasvaa lähtö kerrallaan. Laske toteuman ja ennusteen erotuksen 10. ja 90. prosenttipiste. Aloita koko kalibrointiaineistosta ja tarkenna ryhmittäin. Ryhmän prosenttipisteen paino on n/(n+30), loppu tulee ylemmältä tasolta. Valinta 30 on kokeen oletus. Lisää molemmat rajat ennustehintaan.

- Price ryhmittelee ennusteen viiden sentin luokkiin.
- Base ryhmittelee ensin ennustepituuden D+1–3 tai D+4–7 mukaan, sitten ennustehinnan mukaan.
- H100 lisää Baseen 100 muuttujan haun laajennustiedon. H90 tekee saman 90 muuttujalla.

Päämittari on välin leveys plus kymmenkertainen etäisyys välin ulkopuolelle. Pienempi on parempi. Vertaa H100:aa Baseen. Pisteytys ei takaa kattavuutta.

| Menetelmä | Pisteet | Kattavuus | Leveys | Alle | Yli | Voitot Baseen nähden |
|---|---:|---:|---:|---:|---:|---:|
| Price | 23,820 | 70,0 % | 11,55 | 15,8 % | 14,2 % | 3/13 |
| Base | 22,859 | 67,2 % | 10,92 | 16,4 % | 16,5 % | – |
| H100 | 22,960 | 66,4 % | 11,00 | 16,4 % | 17,2 % | 6/13 |
| H90 | 22,797 | 67,2 % | 11,14 | 15,9 % | 16,9 % | 4/13 |

Arkistoennusteen MAE oli 4,731. Viidellä uudella arviointiviikolla Base sai 22,429 ja H100 22,672. H90 voitti näistä vain yhden viikon, vaikka sen yhteispisteet olivat 22,225. F002:n erillinen tarkistus käyttää kolmea lokakuun lähtöä alkuaineistona ja viittä myöhempää arviointiin. Siinä Base sai 29,702 ja H100 30,503. Kattavuus laski 66,1 prosentista 64,9 prosenttiin.

## Miksi suuri raakaero ei riitä?

| Ryhmä | Suppea MAE | Laaja MAE |
|---|---:|---:|
| Kaikki | 3,729 | 5,827 |
| Sama ennustettu hintaluokka ja D+1–7 erikseen | 4,078 | 4,685 |
| Lisäksi sama lähtöviikko | 4,218 | 4,531 |
| Sama viikko, ennustepäivä ja hintaluokka vain uusilla viikoilla | 4,867 | 3,827 |

Suppeassa ryhmässä vähintään kymmenen sentin virheitä oli 93/1 134 ja laajassa 189/1 037. Jälkitarkistuksessa painota kunkin vertailukelpoisen ryhmän keskiarvoja pienemmän osajoukon koolla. Tiukin rajaus jättää 156 ryhmää. Eron suunta vaihtui uusilla viikoilla. Suuri osa alkuperäisestä erosta liittyy siihen, millaisia tunteja ryhmiin valikoitui.

Seuraavaksi varmista ensin perusvälin kattavuus uusilla lähtöpäivillä ja mittaa erikseen alitukset ja ylitykset. Säilytä hintamalli ennallaan.

## Toisto

Aja [F007:n](../F007/README.md) valmistelut ja säilytä yksi F006-tiedostosarja. Python 3.12, CPU. Ensimmäinen komento hakee puuttuvat viikkokopiot ja GFS-ajot. Muut komennot käyttävät paikallista välimuistia. Raportti tulostaa myös viikko- ja hintaluokkakohtaiset tarkistukset.

```sh
python -m research.features.F011.archive
python -m research.features.F011.panel
python -m research.features.F011.report
python -m research.features.F011.check
python -m unittest discover -s research/tests -v
```
