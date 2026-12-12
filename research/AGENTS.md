# Työohje tutkimuksen jatkajalle

Lue ensin repositorion AGENTS.md, [tutkimuksen etusivu](README.md), [koeloki](EXPERIMENTS.md) ja oman kysymyksesi viimeisin tulos. Tarkista haara, lähtöversio ja muiden tekemät muutokset ennen työn aloittamista.

## Rajat

- Tutkimuksen paikka on research-haaran research/. Pidä tuotantokoodi, main, julkaisu ja pull requestit erillään. Käynnistä vain tutkimuksen omia ajureita. Älä käynnistä tuotannon pääohjelmaa tai sen julkaisu- ja tietokantapäivityksiä.
- Haara on julkinen. Varmista erillinen lupa ennen ulkoista kirjoitusta. Älä julkaise tunnuksia, henkilötietoja, keskusteluja, paikallisia polkuja, tietokantoja, raakavientejä, malleja tai välimuisteja. Tarkista todellinen diff myös silloin, kun .gitignore on käytössä.
- Käytä maksuttomia lähteitä. F001 toimii ilman avaimia. Pidä mahdolliset avaimet paikallisessa ympäristössä ja poissa lokeista. Merkitse lähde, käyttöehdot ja yksiköt.

## Yksi paikka kullekin tiedolle

| Paikka | Sisältö |
|---|---|
| README.md | Aloitus, ajokomennot ja linkit teemoihin |
| EXPERIMENTS.md | Pysyvä tunniste, tila, yhden rivin tulos, päätös ja linkki |
| features/ | F-sarjan syötteet, apumallit ja hintamallikokeet |
| hilbert/ | H-sarjan geometria, sokkohaut ja agenttiohjeet |
| tests/ | Verkkoyhteydestä riippumattomat tarkistukset |
| .cache/ | Paikalliset lähdeaineistot ja välitulokset |

1. Valitse ensin koelokista olemassa oleva tunniste. Varaa uudelle kysymykselle seuraava vapaa F- tai H-numero. Älä käytä tunnistetta uudelleen toiseen kysymykseen tai muuta vanhojen kokeiden numerointia.
2. Luo uudelle kokeelle esimerkiksi features/F002/README.md. Sijoita vain kokeen oma koodi sen rinnalle. Jaa yhteinen toteutus teeman sisällä. Siirrä shared/-hakemistoon vasta kun molemmat teemat käyttävät sitä. Jätä aiemmat toimivat polut ja komennot ehjiksi.
3. Pidä koko tulostaulukko yhdessä raportissa. Linkitä siihen koelokista ja tarvittaessa teeman etusivulta. Käytä suhteellisia dokumenttilinkkejä ja täysiä commit-tunnisteita historiallisiin aineistoihin. Säilytä myös epäonnistumiset. Lisää uusinta päivättyyn osioon tai alihakemistoon ja kuvaa muutos.
4. Päivitä koelokin tila samassa muutoksessa. Käytä tiloja suunniteltu, käynnissä, valmis tai keskeytetty. Erota tutkimustulos tuotantopäätöksestä. Älä merkitse suunnitelmaa toteutuneeksi.

## Mitä kokeesta pitää pystyä selvittämään?

- Kysymys, etukäteen valittu vertailutaso, ainoa tarkoituksella muuttuva asia ja päätöskriteeri.
- Koodiversio, dataversiot, lähteet, aikavyöhykkeet, yksiköt, toimitushetki, ennusteen julkaisuhetki ja keräyshetki. Merkitse puuttuva tieto tuntemattomaksi.
- Komento repositorion juuresta, riippuvuudet, siemenet, parametrit, laite, havaintomäärät, rajaukset ja puuttuvien käsittely. Kirjaa selvästi, jos säilyneillä tiedoilla voi tarkistaa vain koonnin.
- Tulokset, vahvin vastaesimerkki, epävarmuus, päätös ja seuraava koe. Erota mitattu aika arviosta. Tuotantotavoite on alle 120 sekuntia lisäaikaa Jetsonilla ilman uutta raskasta XGBoost-koulutusta.

## Kaksi eri tutkimusmenetelmää

**Hintamallin vertailu.** Lue ensin nykyinen nordpool_predict_fi.py, util/features_pricing.py, util/train_xgb.py ja skaalaus. Kouluta A ja B jokaisella lähtöhetkellä vain silloin saatavilla olleesta datasta. Valitse puumäärä koulutusjoukon sisällä, sovita uudelleen kaikilla kelvollisilla riveillä ja ennusta koko jakso muistissa. Säilytä alkuperäinen tuotantoennuste, perusmallin uusinta ja ehdokas erillään. Käytä samoja testitunteja ja historiallista skaalaushetkeä. Raportoi D+1–7, MAE, RMSE, virheen suunta, piikkiosumat ja väärät hälytykset. Erottele jälkikäteen käytetyt toteumat aidosta ennakosta. Tarkista lähtöpäivien jakauma.

**Hilbert.** Säilytä jäädytetty sokko-ohje ja lukittu arvio erillään toteumasta. Peitä molemmat kohteen hintakentät ja noudata yli seitsemän päivän hintarajaa. Pidä raakarivit ja kiinteät viiden sentin luokat myös harvinaisille osumille. Älä päättele hintaa aikasarjasta. Tämä hintarajaus koskee Hilbert-sokkoja.

## Ennen luovutusta

Aja `python -m unittest discover -s research/tests -v` repositorion juuresta. Tarkista muuttuneet linkit, aineistorajaukset ja tiedostolista. Kirjaa mitä todella ajettiin ja mikä jäi varmistamatta. Seuraavan tekijän on voitava jatkaa ilman keskusteluhistoriaa.
