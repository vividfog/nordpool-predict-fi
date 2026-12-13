# F010 · Erottuvatko hintaparvet?

13.12.2026. **F006a** (kuusi Ruotsin lämpötilaa ja ydinvoimataso) sai päämittarilla 1 073 osumaa, perusavaruus 1 046. Kiinteä lista [0,5), [5,10), [10,15) osuisi jo 1 071 kertaa. F006a löysi 81 kallista tuntia kolmen luokkansa joukkoon ja menetti vastaavasti halpoja osumia. Yleinen osuus peittää eron. Lähimmän yksittäisen luokan valinnassa voitti F008a. Ei tuotantopäätöstä.

**Laajennustarve** on aihe jatkotestiin. F006c:n lähimmän pisteen MAE kasvoi sekä lokakuussa että myöhemmin, kun viides osuma edellytti yli 25 % laajempaa sädettä tai puuttui. Ennustetun 0–5 sentin luokan sisällä ero oli pienempi (4,48 → 5,07). Luokassa 15–20 suunta vaihtui (11,56 → 10,24, suppeassa ryhmässä vain 13 tuntia). Seuraavaksi testaa uudella aineistolla, parantaako säde virhevälin arviointia verrattuna pelkkään ennustettuun hintaluokkaan.

**Vastaesimerkki.** 40–45 sentin luokan kaikki kuusi F006a-osumaa tulivat yhdeltä päivältä 26.11.2026. Vähintään 25 sentin 85 tunnista oikea luokka mahtui F006a:n kolmen kärkeen vain 14 kertaa. Kahdesta puuttuvasta luokasta huolimatta suurin ongelma on siis järjestys. Jälkikäteen rajatuista A:n lähimmän etäisyysneljänneksen 84 vähintään kymmenen sentin virheestä 69 jäi jäljelle F006a:ssa. Tämä rajaus suosii muita malleja. Katso myös kaikkien tuntien virheet.

## Asetelma ja toisto

Lähtökoodi `2cd852e9a880f9e483a6bf5a79681deca8ef8d40`. Sama 13.12.2026 kerätty aineisto, alkuperäisten julkaisuaikojen epävarmuus, yksiköt ja lähteet kuin [F007:ssä](../F007/README.md) ja [F008:ssa](../F008/README.md). Kolme lokakuun ja viisi marras–joulukuun torstailähtöä klo 06 Suomen aikaa. Myös erillinen 10.12. lähtö, josta näytetään tunnetut illat. Kaikki 1 407 tuntia laskettiin seitsemällä muuttujajoukolla CPU:lla. Ei uusia koulutuksia. Vain [H002:n](../../hilbert/H002/README.md) geometria, hintaraja yli seitsemän päivää ja sama paikallinen kellotunti. Kaikilla avaruuksilla samat täydelliset historiarivit. Ensimmäisellä viikolla kaksi lumivesikoordinaattia painolla nolla. Kolmen lämpötilan osajoukot skaalattu täyden ryhmän painoon. Toteumat liitetään vasta hakujen jälkeen. F006c:n lähimmät hinnat tarkistettiin H002:ta vasten.

Valmistele F007 välimuisteineen ja säilytä yksi F006-tiedostosarja. Tulosteet jäävät paikallisiksi. scores.csv sisältää myös kaikkien luokkien etäisyydet ja lähimmän havaintopäivän UTC-nanosekunteina. Yksittäiset raakarivit saa H002:n tuntihaulla.

```sh
python -m unittest discover -s research/tests -v
python -m research.features.F010.run
python -m research.features.F010.report
```

## Taulukoiden lukuohje

- top1 ja päämittari top3 laskevat oikean luokan osumat. Luokan etäisyys on sen lähimmän pisteen etäisyys. Tasatilanteessa käytetään huonointa sijaa. Puuttuva luokka (missing) on huti. Rank on keskimääräinen sijoitus ja margin mediaani luvusta 1 − oikean etäisyys / lähimmän muun etäisyys saatavilla olevista luokista.
- flip laskee voittajaluokan vaihdot lähimmän historiapäivän poistossa kiinteillä skaaloilla. Spread on viiden lähimmän eri päivän hinnan vaihteluvälin mediaani, error lähimmän hinnan MAE ja far vähintään 10 sentin virheiden määrä. Hinnat snt/kWh sis. alv.
- Gains ja losses ovat muutokset A:han, weeks voitetut viikot. Bucket −1 on negatiivinen, 0–19 viiden sentin luokat alkaen nollasta (100 mukana viimeisessä), 20 yli sadan. N on toteumien määrä.
- Kalliit tunnit tarkoittavat vähintään 15 senttiä (257 h). High laskee lähimmän hinnan osumat tällä rajalla ja false väärät hälytykset muilta tunneilta. top3_25 koskee vähintään 25 sentin tunteja.
- Expansion jakaa voittajaluokan viidennen eri päivän etäisyyden lähimmän etäisyydellä. Puuttuva viides kuuluu ylimpään ryhmään. Luokkarajat pysyvät samoina. Laajennus- ja viikonlopputauluissa top1, top3 ja flip ovat osuuksia. Wide tarkoittaa suhdetta yli 1,25 tai puuttuvaa viidettä. Ryhmittelyt ovat kuvailevia. Viikonloppuna truth ja nearest ovat iltakeskiarvoja.

## Kaikki 1 336 tuntia

| model | top1 | top3 | missing | flip | far | rank | margin | spread | error |
|---|---|---|---|---|---|---|---|---|---|
| A | 660 | 1046 | 2 | 627 | 307 | 2.373 | -0.003 | 8.162 | 5.98 |
| F008a | 671 | 1050 | 2 | 645 | 288 | 2.367 | 0.002 | 7.881 | 5.847 |
| F008b | 636 | 1038 | 2 | 615 | 303 | 2.401 | -0.013 | 7.853 | 6.042 |
| F002 | 651 | 1042 | 2 | 624 | 305 | 2.394 | -0.006 | 7.859 | 6.037 |
| F006a | 650 | 1073 | 2 | 602 | 276 | 2.355 | -0.005 | 7.074 | 5.749 |
| F006b | 638 | 1041 | 2 | 675 | 301 | 2.412 | -0.013 | 8.231 | 6.017 |
| F006c | 632 | 1070 | 2 | 642 | 297 | 2.374 | -0.011 | 7.564 | 5.999 |

## Oikea luokka kolmen lähimmän joukossa

| model | Loka | Marras–joulu | gains | losses | weeks |
|---|---|---|---|---|---|
| A | 440 | 606 | 0 | 0 | 0 |
| F008a | 442 | 608 | 17 | 13 | 4 |
| F008b | 441 | 597 | 17 | 25 | 2 |
| F002 | 441 | 601 | 18 | 22 | 3 |
| F006a | 445 | 628 | 85 | 58 | 6 |
| F006b | 443 | 598 | 31 | 36 | 4 |
| F006c | 443 | 627 | 85 | 61 | 6 |

| issue | A | F008a | F008b | F002 | F006a | F006b | F006c |
|---|---|---|---|---|---|---|---|
| 2026-10-01 | 149 | 151 | 150 | 149 | 152 | 156 | 155 |
| 2026-10-08 | 145 | 146 | 146 | 147 | 143 | 140 | 139 |
| 2026-10-15 | 146 | 145 | 145 | 145 | 150 | 147 | 149 |
| 2026-11-05 | 112 | 111 | 111 | 111 | 116 | 113 | 123 |
| 2026-11-12 | 118 | 114 | 116 | 114 | 116 | 111 | 113 |
| 2026-11-19 | 123 | 129 | 122 | 125 | 130 | 126 | 132 |
| 2026-11-26 | 117 | 119 | 117 | 119 | 123 | 116 | 118 |
| 2026-12-03 | 136 | 135 | 131 | 132 | 143 | 132 | 141 |

## Hintaluokat

| bucket | N | A | F008a | F008b | F002 | F006a | F006b | F006c |
|---|---|---|---|---|---|---|---|---|
| -1 | 8 | 8 | 8 | 8 | 8 | 7 | 8 | 8 |
| 0 | 798 | 772 | 774 | 773 | 772 | 786 | 776 | 782 |
| 1 | 196 | 152 | 155 | 148 | 153 | 162 | 144 | 163 |
| 2 | 77 | 40 | 42 | 38 | 41 | 37 | 41 | 37 |
| 3 | 108 | 43 | 42 | 42 | 39 | 54 | 42 | 51 |
| 4 | 64 | 18 | 18 | 17 | 18 | 13 | 18 | 17 |
| 5 | 33 | 7 | 5 | 6 | 5 | 6 | 5 | 3 |
| 6 | 24 | 5 | 5 | 5 | 5 | 1 | 6 | 2 |
| 7 | 9 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| 8 | 19 | 0 | 0 | 0 | 0 | 6 | 0 | 6 |
| 9 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 10 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 13 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 14 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 17 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 18 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 19 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 20 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Kalliit tunnit

| model | top1 | top3 | high | false | top3_25 | error |
|---|---|---|---|---|---|---|
| A | 22 | 74 | 81 | 101 | 13 | 14.011 |
| F008a | 22 | 71 | 83 | 94 | 11 | 13.861 |
| F008b | 16 | 71 | 75 | 97 | 12 | 14.365 |
| F002 | 18 | 68 | 77 | 104 | 11 | 14.192 |
| F006a | 20 | 81 | 78 | 76 | 14 | 14.373 |
| F006b | 24 | 72 | 77 | 111 | 12 | 13.778 |
| F006c | 26 | 80 | 81 | 103 | 12 | 13.583 |

## Haun laajennus

A

| expansion | N | top1 | top3 | flip | error |
|---|---|---|---|---|---|
| (0.0, 1.25] | 582 | 0.631 | 0.84 | 0.304 | 4.709 |
| (1.25, 1.5] | 461 | 0.438 | 0.74 | 0.549 | 5.989 |
| (1.5, 2.0] | 237 | 0.354 | 0.751 | 0.646 | 7.289 |
| (2.0, inf] | 56 | 0.125 | 0.679 | 0.786 | 13.567 |

F006c

| expansion | N | top1 | top3 | flip | error |
|---|---|---|---|---|---|
| (0.0, 1.25] | 660 | 0.579 | 0.868 | 0.321 | 4.746 |
| (1.25, 1.5] | 413 | 0.438 | 0.76 | 0.562 | 6.392 |
| (1.5, 2.0] | 201 | 0.308 | 0.756 | 0.711 | 6.735 |
| (2.0, inf] | 62 | 0.113 | 0.5 | 0.887 | 14.338 |

## Lisätarkistukset

Läheiset ristiriidat A:ssa 84

| model | error | far |
|---|---|---|
| A | 17.707 | 84 |
| F002 | 17.619 | 84 |
| F006a | 16.539 | 69 |
| F006b | 17.388 | 78 |
| F006c | 16.747 | 69 |
| F008a | 16.853 | 81 |
| F008b | 17.454 | 82 |

F006a ja puuttuvien viidensien havaintojen määrä 19

| period | wide | size | mean |
|---|---|---|---|
| Loka | False | 263 | 3.135 |
| Loka | True | 238 | 5.372 |
| Marras–joulu | False | 406 | 5.531 |
| Marras–joulu | True | 429 | 7.767 |

| predicted | wide | size | mean |
|---|---|---|---|
| -1 | False | 3 | 1.78 |
| -1 | True | 16 | 1.608 |
| 0 | False | 588 | 4.355 |
| 0 | True | 307 | 5.409 |
| 1 | False | 52 | 5.085 |
| 1 | True | 152 | 5.375 |
| 2 | False | 19 | 7.926 |
| 2 | True | 45 | 8.857 |
| 3 | False | 7 | 12.743 |
| 3 | True | 86 | 9.835 |
| 4 | True | 13 | 10.765 |
| 5 | True | 11 | 13.513 |
| 6 | True | 11 | 9.226 |
| 7 | True | 5 | 11.711 |
| 8 | True | 11 | 14.955 |
| 9 | True | 7 | 26.499 |
| 10 | True | 3 | 21.502 |

F006c ja puuttuvien viidensien havaintojen määrä 25

| period | wide | size | mean |
|---|---|---|---|
| Loka | False | 259 | 3.161 |
| Loka | True | 242 | 4.935 |
| Marras–joulu | False | 401 | 5.77 |
| Marras–joulu | True | 434 | 8.498 |

| predicted | wide | size | mean |
|---|---|---|---|
| -1 | False | 6 | 1.836 |
| -1 | True | 11 | 1.389 |
| 0 | False | 556 | 4.479 |
| 0 | True | 293 | 5.075 |
| 1 | False | 64 | 5.088 |
| 1 | True | 141 | 5.995 |
| 2 | False | 21 | 7.41 |
| 2 | True | 60 | 8.597 |
| 3 | False | 13 | 11.555 |
| 3 | True | 97 | 10.237 |
| 4 | True | 19 | 10.452 |
| 5 | True | 12 | 14.18 |
| 6 | True | 10 | 8.936 |
| 7 | True | 6 | 9.99 |
| 8 | True | 14 | 12.147 |
| 9 | True | 10 | 27.372 |
| 10 | True | 3 | 21.502 |

## Erillinen viikonloppu klo 18–23

| day | model | truth | nearest | error | top3 |
|---|---|---|---|---|---|
| 12 | A | 6.584 | 11.725 | 5.141 | 0.833 |
| 12 | F002 | 6.584 | 12.545 | 5.961 | 0.667 |
| 12 | F006a | 6.584 | 9.115 | 6.785 | 0.667 |
| 12 | F006b | 6.584 | 11.781 | 5.197 | 0.667 |
| 12 | F006c | 6.584 | 4.071 | 3.807 | 0.333 |
| 12 | F008a | 6.584 | 12.545 | 5.961 | 0.667 |
| 12 | F008b | 6.584 | 11.725 | 5.141 | 0.5 |
| 13 | A | 17.236 | 8.3 | 9.276 | 0.833 |
| 13 | F002 | 17.236 | 17.067 | 1.2 | 0.833 |
| 13 | F006a | 17.236 | 14.299 | 3.325 | 0.833 |
| 13 | F006b | 17.236 | 16.916 | 1.049 | 0.833 |
| 13 | F006c | 17.236 | 17.13 | 1.263 | 0.833 |
| 13 | F008a | 17.236 | 17.067 | 1.2 | 0.833 |
| 13 | F008b | 17.236 | 17.067 | 1.2 | 0.833 |

