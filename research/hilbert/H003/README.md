# H003 · Mikä hinta saa parhaat perusteet?

14.12.2026. **Lukittu arvio 18 snt/kWh, luokka 15–20.** Kohde oli keskiviikko 9.12.2026 klo 12 Suomessa. Tapaus valittiin tiedossa olevan kalliin yllätyksen perusteella. Sokkoutettu arvio jäi vähintään 12 senttiä liian matalaksi. Yksi tarkoituksella valittu tapaus ei mittaa menetelmän keskimääräistä virhettä.

## Valinta ja sokkoutus

Lähtökoodi `eff86637ce6e0fe8e2449cf8881b185a3b636f1a`. Valitsin käytti kuutta [F006:n](../../features/F006/README.md) arkistotiedostoa. Ehtoina olivat klo 07–21, D+1–7, verollinen toteuma 30–50 snt/kWh ja vähintään 15 sentin aliarvio tallennetussa ennusteessa. Aiemmin käsiteltyjä tunteja rajattiin pois. Jäljelle jääneistä valittiin pienin SHA-256 arvolle H003 ja Suomen aikavyöhykkeellisen pandas-aikaleiman merkkijono yhdistettyinä. [Valitsin](choose.py) tulostaa vain kohteen ja lähtöajan. Tarkkaa toteumaa ei raportoida.

Kolme riippumatonta kielimalliajoa sai [alkuperäisen oppaan](../README.md), [agenttiohjeen](../agents.md) ja samat 4 293 historiariviä sekä kohteen Q. Kaikki rivit olivat haettavissa SQLite- ja CSV-muodossa. Hintaehto, toteuma ja malliennuste eivät olleet arvioijien tiedossa. Tiedostojen käyttö rajattiin ohjeella samassa työtilassa. Järjestäjä tiesi valintakriteerin.

Kukin ajo tutki ensin kaikki 22 hintahypoteesia. Hae jokaiseen luokkaan paras todellinen osuma ja vahvin vastanäyttö. Tarkista harvinaiset rivit, täsmätunti, tunnin jousto, arkipäivät ja riippumattomat päivät. Älä ennusta aikasarjasta. Järjestä vaihtoehdot vasta pyyhkäisyn jälkeen. Ensimmäinen ajo tutki tuotantoyhdistelmiä, rajareittejä ja lämpötilakarttaa, toinen alueellisia tuulia ja Ruotsin ydinvoimaa, kolmas tiheyttä, päivän poistamista ja säävirheitä.

Neljäs ajo sai kaikki kolme raporttia ja teki omat lisähakunsa. Se valitsi perustelluimman luokan ja tarkensi hinnan vasta sen sisällä. Painoja ei laskettu yhteen. [Lukittu päätös](decision.md) kuvaa ankkurin, korjauksen ja tärkeimmät vastaesimerkit. Korjaus 16,5952 → 18 oli harkinnanvarainen.

## Hintapyyhkäisy

N on tuntimäärä klo 11–13. A, B ja C ovat edellä mainittujen kolmen tutkimuksen harkinnanvaraiset painot sadasta. Ne eivät ole kalibroituja todennäköisyyksiä. Nolla voi tarkoittaa myös puuttuvaa aineistoa. Viimeinen sarake kertoo esimerkin tai vastahavainnon. Tunnisteet viittaavat paikalliseen tauluun.

| snt/kWh | N | A | B | C | Havainto |
|---|---:|---:|---:|---:|---|
| <0 |181|0|0|1|R1985 oli lämpimämpi ja tuulisempi.|
| 0–5 |2086|4|4|7|R3241, Ruotsin ydinvoimaa 1 362 MW enemmän.|
| 5–10 |878|20|14|17|R3230, Suomen tuulta 518 MW enemmän.|
| 10–15 |642|32|28|19|R4258, 11,30 senttiä ja 3,34 astetta lämpimämpää.|
| 15–20 |275|23|24|23|R3163 pysyi D84:n kärjessä kaikissa neljässä rajauksessa.|
| 20–25 |105|10|17|14|R4273, tuulta noin 1 501 MW enemmän ja ydintä 680 MW vähemmän.|
| 25–30 |49|8|11|15|R4255, 28,12 senttiä. D100:n kolme lähintä arkituntia samalta päivältä.|
| 30–35 |36|2|2|2|R4278, lämpötila lähellä, Suomen ydinvoimaa 1 123 MW vähemmän.|
| 35–40 |13|0|0|1|R3397, 8,7 astetta kylmempää.|
| 40–45 |10|1|0|1|R4277, Suomen ydinvoimaa 1 243 MW vähemmän.|
| 45–50 |5|0|0|0|R4203, tuulta ja ydintä yhteensä noin 3 215 MW vähemmän.|
| 50–55 |3|0|0|0|R3384, −12 °C.|
| 55–60 |5|0|0|0|R3388, −9,72 °C.|
| 60–65 |2|0|0|0|R3389, −9,24 °C.|
| 65–70 |0|0|0|0|Ei havaintoja.|
| 70–75 |0|0|0|0|Ei havaintoja.|
| 75–80 |0|0|0|0|Ei havaintoja.|
| 80–85 |0|0|0|0|Ei havaintoja.|
| 85–90 |0|0|0|0|Ei havaintoja.|
| 90–95 |0|0|0|0|Ei havaintoja.|
| 95–100 |1|0|0|0|Yksi pakkaspäivä.|
| >100 |2|0|0|0|Sama pakkaspäivä.|

D100:n lähin vaihtui lauantain 3,88 sentistä arjen 28,12 senttiin. Kun 19.11.2026 poistettiin, lähin arjen täsmätunti maksoi 21,16 ja tunnin joustolla lähin arkitunti 9,66 senttiä. Ruotsin tilanne jää keskeiseksi epävarmuudeksi. Tuontikapasiteetti ei kerro, millä hinnalla sähköä tarjottiin.

## Lukituksen jälkeen

Suomen tuulivoima oli 3.12. ennusteessa 1 838,94 MW ja 10.12. kantaversiossa 309,33 MW. Myöhempi kantatieto voi sisältää täydennyksiä. Vain tämän luvun vaihtaminen siirsi arkipäivien D4-haun kärjen 9,27 sentistä 10,43 senttiin. Pelkkä tuuliluvun korjaaminen ei nostanut lähintä havaintoa piikkiluokkaan. Tätä tarkistusta ei käytetty valintaan.

## Toisto

Aineistot kerätty 13.–14.12.2026. [F006:n](../../features/F006/README.md) ja [H002:n](../H002/README.md) ympäristö, lähteet ja käyttöehdot. Lähtö 3.12. klo 06 Suomen aikaa, D+6. Git-kopio `e058d7a0c3ae7a6e64c19aad8de5f63a49e96145`. Tarkkoja julkaisuhetkiä ei ole varmennettu. Historiassa sama paikallinen tunti ±1 h ennen 2.12. klo 00. Kohteen piirteet ovat ennusteita. Historia sisältää myöhemmin päivittyneitä tietoja.

Valmistele F006:n välimuisti. Aja repositorion juuresta CPU:lla. Ensimmäinen komento tarkistaa valinnan. Toinen rakentaa paikallisen aineiston. Kolmas tarkistaa testit. Älä anna arvioijille valitsinta, tulosraporttia tai testejä.

```sh
python -m research.hilbert.H003.choose
python -m research.hilbert.H003.build
python -m unittest discover -s research/tests -v
```

D84 ja D4 noudattavat [alkuperäistä hakua](../toisto.py). D100 käyttää H002:n painoja. D84:n ja D100:n etäisyys jää puuttumaan vajailla riveillä. D4 säilyttää käytettävissä olevat asemaparit. Testaa erikseen eri päivät ja alkuperäiset arvot. Koodi toistaa aineiston, ei kielimallin vapaata harkintaa.
