# F008 · Mitkä Ruotsin lisämuuttujat kannattaa säilyttää?

13.12.2026. Vertailutaso on F002. Jatkoon pääsyn ehtona oli pienempi MAE erikseen lokakuussa ja marras–joulukuussa. Tarkistetaan myös osumat, väärät hälytykset ja herkkyys yksittäisen lähtöviikon poistolle. Aineisto on jo tuttu aiemmista kokeista.

## Asetelma

Suomen 90 perusmuuttujaa säilyvät. Aiemmasta F006c:stä saadaan tuuliryhmän poistolla F006a ja ydinvoiman poistolla F006b. F002 on näiden molempien poisto ja A jättää pois myös lämpötilat. Nämä vertailurivit käytetään sellaisinaan uudelleen.

| Uusi malli | Lähtömalli ja poisto | Jäljelle jäävä lisäys | Muuttujia yhteensä |
|---|---|---|---:|
| F008a | F002 ilman eteläistä kolmikkoa | Markbygdenin, Blaklidenin ja Häjsbergetin lämpötilat | 93 |
| F008b | F002 ilman ensimmäistä kolmikkoa | Tukholman, Malmön ja Göteborgin lämpötilat | 93 |
| F008c | F006c ilman kuutta lämpötilaa | Kolme eteläistä tuulta ja viimeisin Ruotsin ydinvoimataso | 94 |

F008c:n yhden ryhmän poiston vaikutus luetaan suhteessa F006c:hen. F002 kertoo, kannattaisiko lämpötilat vaihtaa tähän yhdistelmään. Kokeessa ei testattu Suomen perusmuuttujien poistamista. Muuttujamäärän muutos vaikuttaa myös XGBoostin satunnaiseen sarakeotantaan.

Lähtöversio `c4b39e30d92a15bb79d21da06084c376fb51ec1f`. [F007](../F007/README.md) ja [F006](../F006/README.md) yksilöivät samat aineistoversiot, käyttöehdot, lähteet ja mittarit. Käytettiin 13.12.2026 kerättyä välimuistia. Open-Meteon keskiviikon klo 18 UTC GFS-ajo ja Energy-Chartsin ennen lähtöpäivän klo 00 UTC rajaa tunnetuksi oletettu tuotanto. Alkuperäisiä julkaisuhetkiä ja mahdollisia jälkikorjauksia ei pystytty varmistamaan. Ensimmäisen lokakuun lähdön kaksi puuttuvaa lumivesiennustetta säilyvät puuttuvina.

Kaikki yhdeksän lähtöä torstaina klo 06 Suomen aikaa. Kolme lokakuun viikkoa (501 h), viisi viikkoa lähdöistä 5.11.–3.12. (835 h) ja erillinen 10.12. lähtö (71 h). Ensimmäinen jo hinnoiteltu keskiyö poistetaan kustakin lähdöstä. D+1 on aina perjantai. Viikonpäivää ja ennustepituutta ei voi erottaa.

27 uutta kaksivaiheista XGBoost 3.0.5 CPU-koulutusta, yksi säie mallia kohti, enintään kahdeksan rinnakkain. Tuotannon siemen 42, parametrit ja koulutusrivien rajaus. Jokaisessa lähdössä puumäärä valitaan sen omasta historiasta ja malli sovitetaan uudelleen koko kelvolliseen historiaan. Yksi muistissa oleva malli ennustaa koko viikon. Tuotannon skaalaus lasketaan kyseisen lähtöhetken mukaan. Jetsonin suorituskykyä ei mitattu.

## Toisto

Aja ensin [F007:n](../F007/README.md) valmistelu ja vertailut, mukaan lukien F006-tiedostot ja lokakuun toteumat. F008 käyttää vain paikallista välimuistia. Anna raportille yksi F006-tiedosto kutakin lähtöä kohti. Uusinta korvaa aiemmat paikalliset F008-tulokset.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -m unittest discover -s research/tests -v
for m in F008a F008b F008c
do
    for d in 10-01 10-08 10-15 11-05 11-12 11-19 11-26 12-03 12-10
    do
        python -m research.features.F008.run "2026-$d" "$m"
    done
done
python -m research.features.F008.report research/.cache/F006/*/*.csv
```

## Tulokset

Hinnat snt/kWh. MAE on itseisarvovirheen keskiarvo, RMSE neliöllisen keskivirheen neliöjuuri ja bias keskimääräinen ennuste miinus toteuma. Sarakkeet 15 ja 25 näyttävät osumat / väärät hälytykset, kun kynnys valitaan jälkikäteen samalla väärien hälytysten budjetilla (5 % ja 1 % rajan alittavista tunneista). Direct käyttää hintarajaa sellaisenaan. MAE15 ja MAE25 kattavat todelliset vähintään kyseisen hintaiset tunnit. Toinen taulukko näyttää MAE:n ennustepäivittäin.

### Lokakuu

| Malli | MAE | RMSE | bias | 15 | direct15 | MAE15 | 25 | direct25 | MAE25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 3.3979 | 5.1961 | 0.5632 | 12/22 | 7/10 | 11.5336 | 1/4 | 0/0 | 18.8783 |
| F002 | 3.208 | 5.1093 | 0.3304 | 11/22 | 10/7 | 11.6228 | 1/4 | 0/0 | 18.8452 |
| F006a | 3.3789 | 5.1979 | 0.7336 | 12/22 | 10/11 | 10.9708 | 1/4 | 0/0 | 18.2944 |
| F006b | 3.2701 | 5.003 | 0.6496 | 16/22 | 5/10 | 11.0342 | 0/4 | 0/0 | 18.5755 |
| F006c | 3.4291 | 5.0385 | 0.9736 | 15/22 | 10/12 | 10.2517 | 1/4 | 0/0 | 17.8296 |
| F008a | 3.3188 | 5.1399 | 0.4569 | 11/22 | 6/9 | 11.5648 | 1/4 | 0/0 | 18.7309 |
| F008b | 3.2188 | 5.1222 | 0.3919 | 10/22 | 6/9 | 11.7528 | 1/4 | 0/0 | 18.7195 |
| F008c | 3.6 | 5.1669 | 1.1362 | 15/22 | 9/15 | 10.3807 | 0/4 | 0/0 | 17.8626 |


| Malli | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 1.2477 | 1.6374 | 4.0357 | 3.3954 | 5.1099 | 3.1831 | 5.0868 |
| F002 | 1.055 | 1.6159 | 3.8718 | 3.1271 | 4.956 | 2.7809 | 4.9599 |
| F006a | 1.1276 | 1.848 | 4.2515 | 3.3078 | 5.0189 | 2.9147 | 5.0897 |
| F006b | 0.9064 | 1.6941 | 3.9257 | 3.5319 | 4.8884 | 3.3197 | 4.5259 |
| F006c | 1.0925 | 2.0207 | 4.1248 | 3.7532 | 4.8679 | 3.4585 | 4.5891 |
| F008a | 1.0156 | 1.6641 | 4.1702 | 3.2969 | 4.9791 | 3.0383 | 4.9717 |
| F008b | 1.1098 | 1.6271 | 3.7488 | 3.2486 | 4.8594 | 2.7968 | 5.053 |
| F008c | 1.087 | 2.1119 | 4.3061 | 3.9896 | 5.0655 | 3.7681 | 4.767 |


### Marras–joulukuu

| Malli | MAE | RMSE | bias | 15 | direct15 | MAE15 | 25 | direct25 | MAE25 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 5.8653 | 8.4777 | -1.6124 | 47/31 | 63/43 | 12.8996 | 12/7 | 12/4 | 17.6618 |
| F002 | 5.7339 | 8.5544 | -1.7318 | 54/31 | 66/40 | 12.8463 | 13/7 | 13/5 | 17.3895 |
| F006a | 5.8606 | 8.4704 | -1.2231 | 53/31 | 76/51 | 12.1641 | 11/7 | 13/9 | 16.361 |
| F006b | 5.8342 | 8.6755 | -1.6805 | 45/31 | 60/41 | 13.0207 | 13/7 | 12/4 | 17.9272 |
| F006c | 5.9205 | 8.5896 | -1.1402 | 50/31 | 76/55 | 12.241 | 12/7 | 12/7 | 16.603 |
| F008a | 5.5547 | 8.4204 | -1.9785 | 58/31 | 59/36 | 13.0132 | 13/7 | 12/5 | 17.9204 |
| F008b | 5.9992 | 8.7036 | -1.4909 | 50/31 | 66/50 | 12.9189 | 13/7 | 12/4 | 17.445 |
| F008c | 5.9977 | 8.5677 | -1.1206 | 47/31 | 66/52 | 12.3956 | 9/7 | 11/9 | 17.1522 |


| Malli | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 3.6631 | 2.1515 | 2.0514 | 5.943 | 8.3968 | 10.1146 | 8.6449 |
| F002 | 3.577 | 1.5531 | 1.3119 | 5.389 | 8.1329 | 10.4743 | 9.6091 |
| F006a | 3.9981 | 1.8819 | 1.5161 | 5.8759 | 8.0676 | 10.2427 | 9.3641 |
| F006b | 3.4473 | 1.6494 | 1.5012 | 5.4482 | 7.8224 | 10.8914 | 9.9803 |
| F006c | 3.896 | 2.0294 | 1.4865 | 5.7336 | 7.9593 | 10.4271 | 9.8269 |
| F008a | 3.2899 | 1.4722 | 1.3865 | 5.394 | 8.1421 | 10.0326 | 9.0714 |
| F008b | 3.6182 | 1.843 | 1.6504 | 5.8103 | 8.1079 | 10.9042 | 9.961 |
| F008c | 4.2782 | 2.2954 | 2.0265 | 6.0535 | 8.0688 | 10.3802 | 8.8098 |


### Kaikki kahdeksan kokonaista lähtöä

Delta on MAE-ero F002:een, wins sitä pienemmän MAE:n saaneiden lähtöjen määrä. Omit-sarakkeet näyttävät eron pienimmän ja suurimman arvon jätettäessä yksi lähtö kerrallaan pois. Transfer kertoo myöhemmän jakson osumat / väärät hälytykset lokakuussa lukituilla rajoilla. Väärien hälytysten tavoitteet 31 ja 7 ylittyivät kaikilla malleilla.

| Malli | MAE | delta | wins | omit_min | omit_max | transfer15 | transfer25 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 4.94 | 0.1533 | 3 | 0.0537 | 0.1956 | 92/73 | 27/42 |
| F002 | 4.7867 | 0.0 | 0 | 0.0 | 0.0 | 101/90 | 35/41 |
| F006a | 4.9299 | 0.1432 | 2 | 0.078 | 0.1794 | 99/69 | 33/54 |
| F006b | 4.8727 | 0.086 | 2 | 0.0679 | 0.0999 | 98/91 | 27/39 |
| F006c | 4.9862 | 0.1995 | 3 | 0.1609 | 0.2327 | 99/83 | 32/60 |
| F008a | 4.7163 | -0.0704 | 5 | -0.1074 | 0.0048 | 89/68 | 22/33 |
| F008b | 4.9565 | 0.1698 | 1 | 0.1127 | 0.1969 | 104/104 | 29/43 |
| F008c | 5.0986 | 0.3119 | 1 | 0.2067 | 0.4091 | 103/78 | 30/54 |


### Erillinen viikonloppu klo 18–23

| Malli | 2026-12-12 | 2026-12-13 |
|---|---:|---:|
| truth | 6.5839 | 17.236 |
| A | 10.2427 | 9.2456 |
| F002 | 11.8301 | 12.1175 |
| F006a | 12.5382 | 12.3286 |
| F006b | 11.3408 | 11.5466 |
| F006c | 11.8792 | 12.4033 |
| F008a | 11.5055 | 10.9704 |
| F008b | 10.7435 | 10.5426 |
| F008c | 10.3075 | 9.8686 |


## Päätös

- F008a voitti F002:n jokaisella viidellä myöhemmällä viikolla, mutta hävisi kaikilla kolmella lokakuun viikolla. Koko otoksen 1,47 prosentin hyöty vaihtui 0,0048 sentin tappioksi poistamalla 26.11. lähtö. F008a oli silti myöhemmällä jaksolla keskimäärin parempi myös ilman kyseistä viikkoa.
- F008a löysi myöhemmin 58 kallista tuntia F002:n 54:ää vastaan 31 väärällä hälytyksellä. Suoralla 15 sentin rajalla osumia tuli vähemmän ja kalliiden tuntien hintavirhe kasvoi. Sunnuntain 13.12. ilta jäi vielä kauemmas toteumasta.
- F008b ei voittanut F002:ta kummallakaan jaksolla. Kuuden lämpötilan poisto F006c:stä heikensi tulosta molemmilla jaksoilla. Uusista ehdokkaista yksikään ei läpäissyt molempien jaksojen ehtoa.
- Säilytä F002 vertailutasona ja F008a uusintakokeessa. Ei tuotantomuutoksia. F009 mittaa yhden mallin päivityksen Jetsonilla. Uusilla eri viikonpäivien lähdöillä tarkista, toistuuko jaksoero.
