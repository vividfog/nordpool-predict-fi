# Sähkövatkaimen olosuhdeparvet
**Työopas seuraavalle agentille · jäädytetty 7.12.2026 · versio 1**

**Avoin sokkokoe.** Tiistai 10.11.2026 klo 19 Suomen aikaa. Lukittu arvio **37 snt/kWh**, hintaväli **35–40 snt/kWh**, historiallinen ankkuri **34,6292 snt/kWh**. Toteuma ja kannan malliennuste ovat avaamatta. 35–40 on pistearvion sisältävä viiden sentin luokka. Arviolle ei ole laskettu luottamusväliä. Säilytä tämä kirjaus myös siinä tapauksessa, että arvio osoittautuu vääräksi.

## Tehtävä yhdellä esimerkillä

Aloita vaikka hinnasta 21,3 snt/kWh. Avaa 20–25 sentin laatikko ja nosta pöydälle jokainen siihen kuuluva sallittu tunti. Jokaisella tunnilla on oma tuulituotantonsa, ydinvoimansa, kolme rajayhteyttään, 29 lämpötilaansa ja muut alla luetellut arvonsa. **Nämä yhdessä samalla tunnilla esiintyneet olosuhteet ovat hinnan parvi.** Kahdella 21,3 sentin tunnilla voi olla keskenään aivan eri olosuhteet. Säilytä molemmat.

Sijoita tutkittava tunti samaan avaruuteen. Tee sama vertailu kaikille viiden sentin väleille 0–100. Kysymys kuuluu: *missä eri hintojen parvissa on oikeita havaintoja juuri tämän pisteen kohdalla, ja mikä raakatiedoissa erottaa siellä kohtaavat parvet?* Kahdessa parvessa voi olla hyviä osumia. Niiden välisen eron näyttäminen on arvokkaampaa kuin väkisin valittu yksiselitteinen vastaus.

Musiikkivertauksessa tunnistetaan kappale usean piirteen yhteisesiintymästä. Tässä sormenjälki voi olla esimerkiksi lämpötilojen **maantieteellinen muoto** yhdessä ydinvoiman ja tietyn rajayhteyden kanssa. Vertaus päättyy siihen. Klo 18, 19 ja 20 ovat itsenäisiä havaintorivejä. Samasta päivästä peräisin olevien rivien riippuvuus huomioidaan näytön vahvuudessa. Niitä ei yhdistetä melodiaksi eikä hinnan kulkusuunnaksi. Fourier-muunnosta ei tarvita.

## Sokkosopimus ja aineisto

- Käytä tehtävään annettua kantaa. Tähän kokeeseen ei tuoda verkosta hintaa, kulutusta, selostetta eikä viikon markkinatunnelmaa.
- Kanta on SQLite, taulu `prediction`, tavallinen polku `data/prediction.db`. Tässä kopiossa on 34 560 tuntiriviä ja 87 saraketta. Aikaleima on UTC-aikaa. Hinnat ovat kannan yksikössä snt/kWh. Jos käytössä on vain `data/dump.sql`, tuo se paikalliseen työkopioon. Tässä dumpissa irrallinen `DELETE FROM sqlite_sequence;` piti ohittaa, koska kohdetaulua ei ollut. Älä tulosta dumpin tietorivejä kohdetta etsiessäsi.
- Kohteelta saa lukea aikaleiman ja 84 nimettyä olosuhdesaraketta. Jätä sekä `Price_cpkWh` että `PricePredict_cpkWh` kokonaan kohdekyselyn ulkopuolelle. Myös valmiit ennuste-JSONit, tuloskirjanpidot, hintaperusteiset liput ja hintaa kuvaavat tekstit voivat purkaa sokon.
- Historialta saa lukea `Price_cpkWh`-toteutuman vain, kun tunti on **yli seitsemän vuorokautta** kohdetta vanhempi. Jäädytetyssä ajossa käytettiin vielä tiukempaa rajaa. Kohde oli `2026-11-10T17:00:00+00:00` ja vertailurajan piti alittua tiukasti ennen `2026-11-02T22:00:00+00:00` eli 3.11. klo 00 Suomen aikaa. Viimeinen kelvollinen vertailutunti oli 2.11. klo 20. Muunna aikavyöhykkeeksi `Europe/Helsinki` ennen kellotuntivertailua.
- Hae ensin sama kellotunti ja sallitussa laajennuksessa myös ±1 tunti. Säilytä kellonaika tuloksissa. Tässä aineistossa oli 1 402 havaintoa kultakin kellotunnilta 18, 19 ja 20 eli 4 206 havaintoa ja 1 402 eri päivää. Arkipäivä ja viikonloppu ovat hyödyllisiä vertailuja, mutta inventoi ensin myös viikonlopun rivit.
- Jokainen kannan rivi kertoo siihen tallennetut arvot. Osa voi olla täydennettyjä arvoja tai myöhemmin päivittyneitä ennusteita. Käytössä oli pääkanta. Toteutunutta ennusteajojen arkistokantaa ei ollut mukana. Ennustehetken suorituskyvyn mittaamiseen tarvitaan oikealta ajohetkeltä säilyneet piirteet. Jos arkisto myöhemmin saadaan, valitse yksi sopiva ajo kutakin toimitustuntia ja ennustehorisonttia kohti. Saman tunnin kymmenen arkistoversiota eivät ole kymmenen markkinatapausta.
- Samassa projektissa on tavallinen hintaennustemalli ja aiempi analogihaku. Niiden antama pisteluku ratkaisee toisen tehtävän. Tämän kokeen voi toistaa suoraan SQL-kannasta liitteen lukukoodilla.

| Kannan koordinaatit | Määrä | Mitä pidetään mukana |
|---|---:|---|
| `t_*`, `ws_*` | 29 + 29 | Suomen asemien lämpötilat ja tuulet, asema tunnisteensa mukaan |
| `eu_ws_*` | 9 | EE 2, DK 2, DE 2 ja SE 3, kullakin oma lukema |
| `WindPowerMW`, `NuclearPowerMW`, `WindPowerCapacityMW` | 3 | Tuulituotanto, ydinvoima ja asennettu tuuliteho erikseen |
| `ImportCapacityMW`, `SE1_FI`, `SE3_FI`, `EE_FI` | 4 | Tuontikapasiteetti sekä sen jakautuminen yhteyksille |
| `*_irradiance` | 5 | Kannan auringonsäteilyä kuvaavat summa, keskiarvo, hajonta, minimi ja maksimi |
| `HydroPrecip_5d_*`, `HydroSWE_*` | 4 | Sadannan ja lumen vesiarvon mediaani ja alempi kymmenespiste |
| `holiday` | 1 | Kannan pyhäpäivämerkintä. Viikonpäivä voidaan lisäksi johtaa paikallisesta aikaleimasta. |

Viiden päivän sadanta on tässä valmiiksi tallennettu yksittäisen rivin ominaisuus. Haku ei rakenna uusia aikasarjoja. Sana *raaka* tarkoittaa tässä kannan tarkinta tarjolla olevaa saraketta. Esimerkiksi säteilyn viisi tunnuslukua ovat jo lähteessä koostettuja. Puuttuva lumen vesiarvo ja mitattu nolla ovat eri asioita.

## Miten Hilbert-avaruus näkyy työssä

Ajattele yhtä tuntia vektorina $x\in\mathbb R^{84}$. Kullekin kellotunnille voidaan ajatella sama koordinaatisto ja oma historiallinen pistejoukko. Hinta on pisteen luokittelutieto. Jos se lisätään etäisyyden koordinaatiksi, kohteen salattu vastaus tarvittaisiin jo kysymyksen esittämiseen.

Watit, asteet, tuulennopeus ja kalenteritieto voivat hyvin osallistua samaan vertailuun. Niiden keskinäinen vaihtosuhde on päätös. Positiivisilla painoilla $w_j$ ja mittakaavoilla $s_j$ yksi mahdollinen sisätulo on $\langle u,v\rangle=\sum_j w_j u_jv_j/s_j^2$. Kohteen $q$ etäisyys historiapisteestä $x$ on silloin $\sqrt{\sum_j w_j((q_j-x_j)/s_j)^2}$. Tämä tekee äärellisulotteisesta avaruudesta Hilbert-avaruuden. Rinnakkain esiintyvien piirteiden ei tarvitse olla tilastollisesti riippumattomia.

Hintavälin $B$ parvi on konkreettisesti $C_B=\{(t_i,x_i):p_i\in B\}$ sallituissa tunneissa. Ensimmäinen tarkastettava asia on parven lähin todellinen havainto. Toinen on, montako eri tuntia **ja päivää** samalla paikalla näkyy. Jos käytät paikallista sädettä $r$, laske jokaiselle parvelle samalla mittarilla lukumäärä $k_B(r)=\#\{i\in B:d(q,x_i)\le r\}$ ja suhde $k_B(r)/N_B$ silloin kun $N_B>0$. Ensimmäinen kertoo montako havaintoa lähellä on, toinen kuinka suuri osa hintaluokan havainnoista osuu lähelle. Esimerkiksi yksi osuma yhdestä ja yksi osuma 1 955 havainnosta kertovat eri asioita. Kumpikaan luku yksin ei anna kohdehinnan todennäköisyyttä. Sädevertailu on mahdollinen jatkohaku, ei 37 sentin laskukaava.

**Miksi kaikki 84 lukua ja useita tapoja katsoa niitä?** 29 lämpötila-anturia säilyttää muodon, jota yhdestä lämpötilasta ei voi palauttaa. Toisaalta samansuuntainen kylmeneminen saisi tasapainottamattomassa etäisyydessä 29 ääntä ja ydinvoima yhden. Pidä jokainen sarake ja raakarivi saatavilla. Käytä koko avaruuden etäisyyttä etsimiseen, osajoukkoa tietyn oletuksen tarkastamiseen ja alkuperäisiä arvoja osuman hyväksymiseen tai hylkäämiseen. Kirjaa kussakin tapauksessa, mitä mittasit.

## Mitkä haut muuttivat tulkintaa

| Vaihe | Kokeessa havaittu tulos | Menetelmän tarkennus ja siitä seuraava työpäätös |
|---|---|---|
| Kaikki sarakkeet yhteen etäisyyteen | Ensimmäinen lukema oli noin 6 snt. Piirreryhmien painotus ja viikonpäivän huomioiminen antoivat noin 19 snt. | Näin suuri muutos mittaria vaihtamalla kertoi herkkyydestä. Palaa kysymykseen *mitä olosuhteita tässä hinnassa toteutui*. Älä käytä piirteistä hintaan koulutettua uutta regressiota. |
| Leveämpi hintaväli, kun näytteitä on vähän | Yläpäähän pyrittiin keräämään vähintään 60 havaintoa. Useaan nimellisesti eri korkeaan hintaan palautui käytännössä sama joukko noin 35 sentin ympäriltä. | Alkuperäinen ajatus laajennustarpeesta on kiinnostava harvinaisuuden mitta. Toteuta varsinainen vertailu kiinteillä 5 sentin väleillä. Säilytä myös yksi ja nolla havaintoa. |
| Kiinteät luokat ja lähin kokonainen vektori | 18.10.2026 klo 19, sunnuntai, maksoi 25,5731 snt. Se oli koko vektorin vertailussa lähin, kun kukin piirreryhmä sai saman painon. | Tämä oli oikea yksittäinen havainto. Tarkasta vielä, miksi eri hintainen havainto voisi olla relevantimpi. Katso asemittain, megawatteina ja yhteyksittäin. |
| Tuotannon kova esirajaus | Esimerkiksi alle 1 500 MW:n tuuliehto hävitti 1 711 MW:n historiallisen tunnin. | Kotimaisen tuotannon erot voivat esiintyä yhdessä vastakkaissuuntaisen tuontikapasiteetin eron kanssa. Käytä tätä ehdokkaiden löytämiseen. Tarkista molemmat suureet ja rajareitit lopuksi erikseen. |
| Lämpötilojen alueellinen muoto, taso, ydinvoima ja tuotanto–kapasiteettivertailu | 2.11.2026 klo 18 nousi arkipäivien kärkeen hinnalla 34,6292. Eri vuoden tiistai 1.10.2024 klo 19 antoi toisen 30–35 sentin tapauksen. Myös halvempia osumia säilyi lähellä. | Tarkasta samankaltaisuuden lisäksi erot halvemmista ja kalliimmista pisteistä. Näytä myös ristiriitaiset anturit. |
| Historiallisesta ankkurista omaan arvioon | Lopullinen piste siirtyi 34,6292:sta **37:ään**. | Vertailutunnin hintaa ei tarvitse kopioida. Kirjaa erikseen olosuhde-ero, sen perusteltu vaikutussuunta ja itse valittu korjaus. Korjauksen senttimäärä oli harkintaa. |

Sensorivertauksen käytännön merkitys näkyy erityisen hyvin huhtikuun vertailutunnissa. Sen keskilämpötila ja ydinvoima näyttävät hyviltä, kunnes lämpötilat katsotaan asemittain ja mukaan avataan säteily sekä lumitieto. Karkeistus olisi hävittänyt juuri sen eron, jota etsittiin.

## Työjärjestys uudelle tunnille

1. **Sulje vastaus ennen hakua.** Kirjaa kohde, aikavyöhyke, sallitut historiatunnit ja hintaraja. Tee erilliset SQL-kyselyt kohteelle ja historialle. Pelkkä hintasarakkeen piilottaminen tulosteesta ei riitä.
2. **Inventoi jokainen hinnan viiden sentin väli.** Käytä alarajaa myöten ja ylärajaan asti niin, että kukin havainto kuuluu yhteen väliin. Ota tasan 100 mukaan viimeiseen väliin. Kirjaa rajauksen ulkopuolelle jääneet määrät. Näytä havaintojen ja päivien lukumäärät sekä täsmälleen saman kellotunnin osuus.
3. **Poimi kustakin välistä kokonaisia rivejä.** Aloita lähimmistä useammalla perustellulla vertailulla ja avaa harvinaisesta välistä vaikka kaikki. Aseta kohde ja ehdokas rinnakkain 84 sarakkeelle. Näytä tuuli- ja ydinvoima alkuperäisinä megawatteina sekä rajakapasiteetit yhteyksittäin. Merkitse puuttuvat. Kahden eri päivän parhaita sarakkeita ei saa yhdistää yhdeksi historialliseksi tunniksi.
4. **Etsi pienin erottava havainto.** Aloita tilanteesta, jossa halpa ja kallis ehdokas näyttävät molemmat hyviltä. Mikä on ensimmäinen sarake tai säilytetty asemakuvio, joka erottaa ne? Tarkasta sama väite myös toisella päivällä sekä lähimmällä sitä vastaan puhuvalla rivillä. Älä poista muita sarakkeita, kun löydät kiinnostavan suunnan.
5. **Kokeile loogisen perustelun kestävyyttä.** Näkyykö ankkuri täsmätunnilla vai vasta ±1 tunnilla? Vaihtuuko se, jos vaadit samaa arki- tai viikonlopputyyppiä? Mikä on paras eri päivän kilpailija? Entä syy hylätä läheinen halpa piste? Kirjaa, mitä nämä kokeet todella muuttavat. Valitse selittävä tekijä mieluiten kohdehintaa tietämättä ja säilytä kilpaileva tulkinta.
6. **Lukitse tulkinta ennen tulosta.** Nimeä ankkurin päivä, kellonaika ja toteuma, korjauksen suunta ja koko, varsinainen arvio sekä tärkein vastahavainto. Jos kaksi hintaa jää yhtä uskottaviksi, kirjaa molemmat perusteineen ja anna pyydetty paras veikkaus. Toteuma avataan vasta käyttäjän pyynnöstä.

## Työstetty tapaus 10.11.2026 klo 19

Kohteessa oli tuulituotantoa **935,351 MW**, ydinvoimaa **2 587,7245 MW** ja tuontikapasiteettia **4 015 MW**. Rajat olivat SE1 **1 799**, SE3 **1 200** ja EE **1 016 MW**. Asennettu tuuliteho oli 8 224,3 MW. Lämpötilojen keskiarvo oli 4,281 °C, kaikkien viiden säteilysarakkeen arvo nolla ja lumen vesiarvon molemmat tunnusluvut nollia. Viiden päivän sadannan mediaani oli 4,5 ja alempi kymmenespiste 0,9. Kaikki 84 kohdearvoa olivat saatavilla. Liitteen `--raw` tulostaa ne asematunnuksineen.

### Alueellinen kuvio, jonka yksi keskiarvo hävittää

Olkoon $T$ yhden tunnin 29 lämpötilan vektori. Ota talteen keskiarvo $m$ ja **kaikki 29 erotusta** $T_j-m$. Niistä saa jokaisen alkuperäisen havainnon takaisin laskemalla $m+(T_j-m)$. Yhteinen lämpötaso ja siitä kohtisuoraan poikkeava alueellinen muoto voidaan nyt vertailla erikseen. Saman aseman arvoa verrataan aina samaan asemaan.

Muotoero $S$ saadaan korottamalla asemakohtaiset poikkeamavektorien erot neliöön, ottamalla niistä keskiarvo ja lopuksi neliöjuuri. Yksikkö on °C. Jos jokainen asema kylmenee tasan kaksi astetta, muotoero on nolla ja tasoero kaksi astetta. Jos maan toinen puoli lämpenee ja toinen kylmenee, keskiarvot voivat osua täsmälleen vaikka muotoero olisi suuri.

Tämän tapauksen arkipäivähaussa käytettiin lisäksi lukua $A=W+N+I$, jossa $W$ on tuulituotanto, $N$ ydinvoima ja $I$ tuontikapasiteetti. Summa auttaa löytämään tunteja, joissa kotimaisen tuotannon ja rajakapasiteetin erot vastasivat toisiaan megawatteina. Siirretty sähkö, muiden maiden ostettavissa oleva energia ja rajakapasiteetti ovat kolme eri asiaa. Siksi avaa summan osat aina uudelleen.

Ehdokkaita järjestänyt mitta oli

$$
D_4(q,x)=\sqrt{(S/0{,}75)^2+
((m_x-m_q)/3)^2+
((N_x-N_q)/400)^2+
((A_x-A_q)/800)^2}.
$$

Mittakaavat olivat 0,75 °C, 3 °C, 400 MW ja 800 MW. Ne olivat tämän etsinnän valintoja. Nämä neljä vertailua eivät kata kaikkia 84 ulottuvuutta. Käytä mittaria tähän jäädytettyyn toistoon ja pidä eri käyttötarkoituksiin kokeiltavat mittarit nimettyinä erikseen. Erityisesti 400 MW:n skaala ei anna senttimäärää ydinvoiman muutokselle.

### Mitä yksittäisillä riveillä näkyi

Tässä $S$ vertaa kyseisen rivin asemakohtaista lämpötilamuotoa kohteen muotoon. Kellonajat ovat paikallisia. Hinnat ovat vain sallitun historian toteumia.

| Tunti | snt/kWh | Tuuli MW | Ydin MW | Tuontikap. MW | Lämpötaso °C | $S$ °C | Miksi rivi kuuluu tarkasteluun |
|---|---:|---:|---:|---:|---:|---:|---|
| **Kohde 10.11.2026 klo 19** | **peitetty** | **935** | **2 588** | **4 015** | **4,28** | – | Tiistai, pimeä |
| 2.11.2026 klo 18 | 34,6292 | 1 711 | 2 617 | 3 314 | 5,75 | 0,431 | Lähin arkipiste neljän ominaisuuden haussa |
| 2.11.2026 klo 19 | 22,2706 | 2 119 | 2 617 | 3 314 | 5,47 | 0,464 | Lähin täsmäkellotunnin arkipiste samalla mittarilla |
| 1.10.2024 klo 19 | 31,3737 | 2 251 | 2 827 | 2 696 | 9,22 | 0,740 | Eri vuoden tiistai, tuuli ja tuontikapasiteetti yhdessä lähellä |
| 18.10.2026 klo 19 | 25,5731 | 993 | 2 110 | 4 031 | 6,03 | 0,733 | Koko vektorin läheinen sunnuntai |
| 18.11.2024 klo 19 | 18,4435 | 703 | 2 574 | 2 991 | 1,20 | 1,030 | Lähes sama ydinvoima, kohdetta kylmempi. Hyödyllinen halvempi kilpailija. |
| 22.9.2026 klo 19 | 38,6003 | 302 | 2 051 | 4 014 | 11,85 | 0,631 | Samanhintaluokkainen arki-ilta, olennaisesti eri kotimainen tuotanto |
| 1.4.2025 klo 18 | 2,5100 | 1 689 | 2 636 | 3 058 | 5,51 | 4,324 | Samantapainen keskilämpö ja ydinvoima, hyvin erilainen alueellinen sää |
| 26.3.2025 klo 18 | 2,7748 | 2 041 | 2 629 | 3 042 | 2,92 | 2,182 | Toinen halpa kevättunti, runsaasti säteilyä ja lunta |

**Mikä nosti 2.11. klo 18 tärkeäksi?** Kohteessa oli 776,139 MW vähemmän tuulituotantoa, 29,5515 MW vähemmän ydinvoimaa ja 701 MW enemmän tuontikapasiteettia. Hakuindeksissä $A$ eroa jäi 104,6905 MW. Lisäkapasiteetti jakautui epätasaisesti. SE3 nousi 400:sta 1 200 MW:iin, SE1 laski 1 898:sta 1 799 MW:iin ja EE pysyi 1 016 MW:ssa. Asennettu tuuliteho oli sama. Kaikki 29 lämpötilaa olivat kohteessa 0,52–2,44 °C kylmempiä ja muotoero oli vain 0,431 °C. Molemmilla tunneilla oli pimeää. Nämä havainnot selittävät, miten aiemman tuotantorajan ulkopuolelle jäänyt rivi löytyi.

**Mikä puhui pelkkää ylös korjaamista vastaan?** Kohteen jokaisella 29 kotimaisella asemalla tuulilukema oli 1,1–7,7 m/s **suurempi**, vaikka kannan tuulituotanto oli pienempi. Ruotsin ja Tanskan kaikilla viidellä pisteellä suunta oli päinvastainen. Viron ja Saksan neljä pistettä olivat kohteessa tuulisempia kuin ankkurissa. Selitystä kotimaisten asemien ja tuotannon ristiriidalle ei vahvistettu. Yhtä lailla täsmätunnin lähin historiallinen osuma maksoi 22,2706 snt. Sen tuulituotanto ylitti kohteen jo 1 184 MW:lla. Kellonajan laajentaminen yhdellä tunnilla vaikutti tämän tapauksen ankkuriin olennaisesti.

**Mitä toinen 30–35 sentin päivä toi lisää?** Lokakuun 2024 tiistaina $W+I$ oli 4 947 MW, kohteessa 4 950,351 MW. Ero oli vain 3,351 MW, vaikka tuulituotanto ja tuontikapasiteetti erikseen poikkesivat huomattavasti. Kohteessa oli 239 MW vähemmän ydinvoimaa, kaikki 29 kotimaista lämpötilaa olivat alempia ja kaikkien yhdeksän ulkomaisen tuulipisteen lukemat pienempiä. Tämä toinen päivä tuki tulkintaa, jossa 30 sentin ylittävä hinta oli uskottava. Asemien samansuuntaisuutta ei pidä laskea 38 riippumattomaksi todisteeksi.

**Miten 2,51 sentin vaihtoehtoa koeteltiin?** Huhtikuun halvan tunnin 5,51 °C ja 2 636 MW ydinvoimaa muistuttivat kohdetta. Lämpötilamuodon ero oli kuitenkin 4,324 °C eli noin kymmenkertainen marraskuun ankkuriin verrattuna. Kohde oli kylmempi vain 13 asemalla 29:stä. Huhtikuun keskimääräinen säteily oli noin 219 ja lumen vesiarvon mediaani noin 112. Kohteessa molemmat olivat nollia. Halpa toteuma säilyy aineistossa, ja pystymme nimeämään, missä suhteessa se on eri tapaus. Yhden huonon halvan verrokin löytäminen ei sulje pois kaikkia halpoja hintoja.

**Mistä juuri 37 tuli?** Ankkurin 34,6292 senttiin lisättiin harkiten **2,3708 snt/kWh**. Yhtenäisesti kylmempi lämpötilakartta sopi suurempaan lämmitystarpeeseen. Kotimaisen tuotannon vähenemistä vastasi lähinnä lisämahdollisuus tuoda sähköä. Kohteen heikommat Ruotsin ja Tanskan tuulet antoivat syyn suhtautua varauksella siihen, että lisäkapasiteetti korvaisi kotimaisen tuotannon yhtä edullisesti. Tämä perusteli kokeessa korjauksen **suunnan**. Käytössä ei ollut tarjouskäyrää, toteutunutta tuontia eikä mitattua kulutusmuutosta, josta **2,3708** olisi johdettavissa. 37 oli kokonaiseksi sentiksi annettu harkittu arvio. Hinta 38,6003 toiselta päivältä osoittaa vain, että 35–40 sentin luokassa esiintyi vastaavan kellonajan havaintoja. Sen tuotantoyhdistelmä poikkesi selvästi kohteesta.

**Paljonko näyttöä jäi, jos sama päivä laskettiin vain kerran?** Neljän ominaisuuden kolme lähintä ma–pe-havaintoa olivat kaikki 2.11. samalta illalta. Kun kustakin päivästä otetaan vain yksi edustaja, kaksi lähintä päivää olivat 34,6292 ja 31,3737 sentin päivät. Kolmantena tuli 25.3.2025 klo 20 hintaan 12,9616 snt. Sen etäisyys 2,067 oli lähes sama kuin 31,3737 sentin pisteen 2,033. Tässä on konkreettinen syy pitää senttiarvion tarkkuus avoimena. Havaintoja ei luettu aikajanana.

### Kaikki hintavaihtoehdot samassa pyyhkäisyssä

Alla on alkuperäisen rajauksen inventaario. Esimerkkiriviksi tulostetaan kunkin luokan lähin $D_4$-havainto kaikkien päivien joukosta. Taulukon tehtävä on tehdä haku toistettavaksi. Arkipäivärajaus, täsmätuntirajaus ja 84 ulottuvuuden vertailu voivat antaa eri rivin. Viimeisen sarakkeen luvut ovat kyseisen yhden rivin tuulituotanto, ydinvoima ja tuontikapasiteetti megawatteina.

| Väli snt/kWh | Tunteja | Päiviä | Klo 19 | Esimerkin päivä ja tunti | Sen hinta | Tuuli / ydin / tuontikap. MW |
|---|---:|---:|---:|---|---:|---|
| 0–5 | 1955 | 719 | 635 | 05.04.2025 klo 18 | 1,8549 | 1986 / 2621 / 3058 |
| 5–10 | 799 | 383 | 264 | 01.11.2026 klo 20 | 8,3395 | 1954 / 2495 / 4114 |
| 10–15 | 589 | 319 | 198 | 25.03.2025 klo 20 | 12,9616 | 2816 / 2629 / 3038 |
| 15–20 | 462 | 268 | 162 | 01.03.2025 klo 18 | 15,6875 | 1690 / 2584 / 3058 |
| 20–25 | 186 | 128 | 73 | 02.11.2026 klo 19 | 22,2706 | 2119 / 2617 / 3314 |
| 25–30 | 66 | 49 | 21 | 18.10.2026 klo 20 | 26,8564 | 1140 / 2110 / 4094 |
| 30–35 | 58 | 45 | 20 | 02.11.2026 klo 18 | 34,6292 | 1711 / 2617 / 3314 |
| 35–40 | 17 | 14 | 7 | 01.10.2024 klo 20 | 36,6736 | 2105 / 2827 / 2696 |
| 40–45 | 4 | 2 | 0 | 22.08.2025 klo 20 | 41,3359 | 72 / 3545 / 2805 |
| 45–50 | 2 | 2 | 1 | 12.09.2024 klo 20 | 49,3579 | 525 / 2894 / 2241 |
| 50–55 | 1 | 1 | 0 | 14.10.2025 klo 20 | 54,9756 | 782 / 4151 / 2691 |
| 55–60 | 2 | 2 | 2 | 14.10.2025 klo 19 | 57,2421 | 639 / 4153 / 2691 |
| 60–65 | 3 | 1 | 1 | 03.02.2026 klo 18 | 61,7250 | 627 / 4206 / 4114 |
| 65–70 | 1 | 1 | 1 | 21.08.2023 klo 19 | 68,1940 | 140 / 2870 / 1886 |
| 70–75 | 0 | 0 | 0 | – | – | – |
| 75–80 | 0 | 0 | 0 | – | – | – |
| 80–85 | 0 | 0 | 0 | – | – | – |
| 85–90 | 0 | 0 | 0 | – | – | – |
| 90–95 | 0 | 0 | 0 | – | – | – |
| 95–100 | 0 | 0 | 0 | – | – | – |

Väleihin kuului **4 145** tuntia. Lisäksi oli **58 negatiivista** ja **3 yli sadan sentin** historiatuntia. Tässä aineistossa 70–100 sentin väleissä ei ollut yhtään näytettä. Niillä ei voi perustella mahdottomuutta. Välillä 60–65 oli kolme näytettä mutta vain yksi päivä. Välillä 40–45 oli neljä näytettä eikä yhtään täsmälleen klo 19. Nämä ovat erilaisia syitä heikkoon tukeen, ja ne kannattaa kirjata erikseen.

## Sudenkuopat ja niiden tunnistaminen

| Vaaran merkki työssä | Mitä tarkastaa heti |
|---|---|
| Sama historiarivi edustaa 50:tä, 70:tä ja 90:tä senttiä. | Näytä rivin todellinen hinta ja luokan alkuperäiset rajat. Tyhjään luokkaan jätetään nolla osumaa. Mahdollinen lisähaku kirjataan erilliseksi herkkyyskokeeksi. |
| ”Klo 19 oli kallis, joten klo 21...” | Tarkasta 21:n oma parvi ja sen olosuhteet. Tunnin sallittu jousto tuo lisää yksittäisiä pisteitä. Se ei oikeuta hinnan kehityskaaren tulkintaa. |
| Histogrammi tai parven keskus näyttää hyvältä mutta esimerkkiriviä ei löydy. | Vaadi jokaiselle esimerkille yksi aikaleima ja sen omat arvot. Keskiarvo voi muodostaa olosuhdeyhdistelmän, jota koskaan ei esiintynyt. |
| ”Sama lämpötila” tarkoittaa vain kahta valtakunnallista keskiarvoa. | Avaa samat asemat samassa järjestyksessä. Vertaa tasoa, muotoa, erojen merkkejä ja poikkeavia asemia. Säilytä myös säteily, lumi ja muut koordinaatit. |
| ”Tuotanto täsmää”, kun tuotantoa on vähemmän ja rajalla on enemmän kapasiteettia. | Kirjoita alkuperäiset luvut eri sarakkeille. Selvitä mikä raja muuttui sekä millaisia ulkomaisia tuulilukemia samalla rivillä näkyy. Markkinavirtaa ei ole päätelty. |
| Hinta näyttää varmalta, koska saman ryhmän 29 saraketta suosii samaa johtopäätöstä. | Erottele yhteinen taso, alueellinen kuvio ja erilliset tietolähteet. Tarkasta myös riippuvuus kokonaistuontikapasiteetin ja kolmen rajasarakkeen välillä. |
| Halpa luokka voittaa, koska sillä on 1 955 mahdollisuutta antaa lähin havainto. Tai kallis luokka voittaa, koska sen ainoa piste näyttää sopivalta. | Näytä lähimpien rivien lisäksi luokan koko, eri päivät ja mahdolliset läheiset pisteet muista hintaluokista. Yksi osuma voi olla paras perusteltu veikkaus, mutta siitä ei voi arvioida luokan hajontaa. |
| Puuttuva sarake parantaa osumaa tai kaunis kaavio hävittää heikon signaalin. | Merkitse puuttuvat nimeltä. Täydellisille vektoreille voi laskea koko etäisyyden. Vajaan vektorin tunnetuilta koordinaateilta laskettu etäisyys on pelkkä alaraja samalla painotuksella. Säilytä vajaa rivi tutkittavana. |
| Hyvä selitys löytyy vasta, kun vaihtaa painoja moneen kertaan. | Tallenna kokeiltu mitta, lähin halvempi kilpailija ja se havainto, joka voisi osoittaa tulkinnan huonoksi. Varmuus vaatii toistoja uusilla sokkokohteilla. |
| Selitys antaa prosenttivarmuuden tai täsmällisen senttikorjauksen. | Kysy, onko luku mitattu muista etukäteen lukituista tapauksista. Tässä tapauksessa korjauksen suunta oli perusteltu hypoteesi ja tarkka suuruus agentin valinta. |

## Miten oppia virheestä myöhemmin

Pidä tämän oppaan versio ja yllä lukittu luku ennallaan. Uudesta sokkotehtävästä kirjataan oma päivätty merkintä. Sen vähimmäissisältö on kohdetunti, sallittu historian takaraja, kellotunnin laajennus, ominaisuuksien versio tai tietokantakopio, ehdokasluokat, ankkuri, vahvin kilpaileva piste, ristiriita ja **ennen tulosta lukittu** senttiarvio. Liitä myös ankkurin etäisyys, samalle paikalle osuneiden eri päivien määrä ja puuttuvat ominaisuudet silloin, kun ne on laskettu. Jos aineisto myöhemmin päivittyy, merkitse käytetty versio.

Vasta kun käyttäjä pyytää avaamaan tuloksen, lisää toteuma omaksi kentäkseen. Laske suunnallinen virhe **toteuma − arvio** ja absoluuttinen virhe sentteinä. Vertaa samalla toteumaa alkuperäiseen ankkurihintaan. Näin erotetaan kaksi eri taitoa: löydettiinkö hyödyllinen historiallinen piste ja paransiko siitä tehty korjaus arviota? Yhden kohteen onnistuminen tai epäonnistuminen ei ratkaise kumpaakaan kysymystä yleisesti.

Kun sokkoarvioita on kertynyt eri päiviltä, laske aiemmista, jo avatuista virheistä esimerkiksi 10. ja 90. prosenttipiste. Niiden lisääminen seuraavaan lukittuun arvioon antaa ehdotuksen keskimmäisen 80 prosentin virhevälille. Tarkista **seuraavissa** kokeissa, kuinka usein toteuma todella jäi väliin. Erota myöhemmin, jos havaintoja riittää, käyttäytyvätkö yhden vertailupäivän tapaukset, ±1 tunnin laajennusta vaatineet tapaukset tai keskenään ristiriitaiset anturit eri tavoin. Tätä *error envelopea* ei ole vielä kalibroitu. Historiallisen hintaparven leveys ja tehtyjen sokkoarvioiden virhejakauma ovat kaksi eri mitattavaa asiaa.

**Lyhyt toimeksianto seuraavalle agentille**

> Pidä uuden tunnin molemmat hintakentät peitettyinä. Muodosta kiinteät 0–100 sentin parvet viiden sentin välein sallitusta, yli seitsemän päivää vanhasta historiasta. Lue kaikki olosuhdekoordinaatit alkuperäisiltä riveiltä. Näytä yksi paras ankkuri, uskottavin eri hintaluokan kilpailija ja niitä erottavat pienetkin luvut. Kerro, muuttuuko valinta täsmätunnilla ja mikä havainto puhuu omaa tulkintaasi vastaan. Lukitse arvio perusteluineen. Avaa toteuma vain pyynnöstä.

