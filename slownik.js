/* Słownik produktów: nazwa|dział|jednostka|ile w opakowaniu|opakowanie|inne nazwy po przecinku. „*” przed nazwą: zwykle mam w domu.
   Służy do rozpoznawania składników z przepisów, zakładania produktów jednym dotknięciem i wykrywania dubli.
   Nie ma tu żadnych danych użytkowników. */
var SLO_T=`Cebula|warz|szt.|1|szt.|cebula żółta,cebula biała,cebula cukrowa,cebulka
Cebula czerwona|warz|szt.|1|szt.|czerwona cebula,cebula purpurowa
Szalotka|warz|szt.|1|szt.|cebula szalotka
Czosnek|warz|ząbków|10|główka|ząbek czosnku,główka czosnku
Marchewka|warz|szt.|1|szt.|marchew
Pietruszka (korzeń)|warz|szt.|1|szt.|korzeń pietruszki,pietruszka korzeń
Seler (korzeń)|warz|szt.|1|szt.|seler korzeniowy,korzeń selera,seler korzeń,seler
Seler naciowy|warz|szt.|1|szt.|łodyga selera,seler naciowy łodyga
Por|warz|szt.|1|szt.|
Ziemniaki|warz|g|1000|siatka ok. 1 kg|kartofle,młode ziemniaki
Bataty|warz|szt.|1|szt.|batat,słodki ziemniak,słodkie ziemniaki
Burak|warz|szt.|1|szt.|buraki,buraczki,czerwone buraki,czerwone buraczki,burak czerwony
Pomidory|warz|szt.|1|szt.|pomidor,pomidory malinowe,pomidor malinowy
Pomidory koktajlowe|warz|g|250|opak. 250 g|pomidorki koktajlowe,pomidorki cherry,pomidory cherry,pomidorki
Papryka czerwona|warz|szt.|1|szt.|czerwona papryka,papryka świeża,papryka
Papryka żółta|warz|szt.|1|szt.|żółta papryka
Papryka zielona|warz|szt.|1|szt.|zielona papryka
Ogórek zielony|warz|szt.|1|szt.|ogórek świeży,ogórek długi,ogórek,świeży ogórek
Ogórki gruntowe|warz|szt.|1|szt.|ogórek gruntowy
Cukinia|warz|szt.|1|szt.|
Bakłażan|warz|szt.|1|szt.|oberżyna
Dynia|warz|g|1000|ok. 1 kg|dynia hokkaido,dynia piżmowa,miąższ dyni
Brokuł|warz|szt.|1|szt.|brokuły,różyczki brokuła
Kalafior|warz|szt.|1|szt.|różyczki kalafiora
Kapusta biała|warz|szt.|1|główka|biała kapusta,kapusta
Kapusta czerwona|warz|szt.|1|główka|czerwona kapusta,kapusta modra
Kapusta pekińska|warz|szt.|1|główka|pekińska
Kapusta kiszona|warz|g|500|opak. 500 g|kiszona kapusta,kapusta kwaszona
Brukselka|warz|g|500|opak. 500 g|kapusta brukselska
Pak choi|warz|szt.|1|szt.|kapusta pak choi,bok choy
Szpinak świeży|warz|g|125|opak. 125 g|szpinak baby,szpinak,liście szpinaku,świeży szpinak
Szpinak mrożony|mroz|g|450|opak. 450 g|mrożony szpinak
Rukola|warz|g|100|opak. 100 g|rucola
Roszponka|warz|g|100|opak. 100 g|
Mix sałat|warz|g|150|opak. 150 g|miks sałat,mieszanka sałat
Sałata lodowa|warz|szt.|1|główka|lodowa sałata
Sałata masłowa|warz|szt.|1|główka|sałata,liście sałaty
Sałata rzymska|warz|szt.|1|główka|rzymska sałata
Rzodkiewka|warz|pęcz.|1|pęczek|rzodkiewki,rzodkiew
Szparagi|warz|pęcz.|1|pęczek|zielone szparagi,białe szparagi
Fasolka szparagowa|warz|g|500|opak. 500 g|fasola szparagowa,zielona fasolka
Bób|warz|g|500|opak. 500 g|bobu,bób młody
Bób mrożony|mroz|g|450|opak. 450 g|mrożony bób
Groszek cukrowy|warz|g|150|opak. 150 g|
Kukurydza kolba|warz|szt.|1|szt.|kolba kukurydzy,kolby kukurydzy
Pieczarki|warz|g|250|opak. 250 g|pieczarka
Boczniaki|warz|g|250|opak. 250 g|boczniak
Grzyby suszone|sosy|g|20|opak. 20 g|suszone grzyby,borowiki suszone,suszone borowiki
Awokado|warz|szt.|1|szt.|
Chili świeże|warz|szt.|1|szt.|papryczka chili,papryczka chilli,papryczka jalapeno,świeże chili,ostra papryczka,chili
Imbir świeży|warz|g|50|kawałek ok. 50 g|imbir,korzeń imbiru,kawałek imbiru,świeży imbir
Trawa cytrynowa|warz|szt.|1|szt.|łodyga trawy cytrynowej
Koperek|warz|pęcz.|1|pęczek|koper,koper świeży
Natka pietruszki|warz|pęcz.|1|pęczek|świeża natka pietruszki,natka,zielona pietruszka,pietruszka zielona,listki pietruszki
Szczypiorek / dymka|warz|pęcz.|1|pęczek|szczypiorek,dymka,cebula dymka,cebulka dymka,zielona cebulka,zielona cebula,szczypior
Kolendra świeża|warz|pęcz.|1|pęczek|świeża kolendra,listki kolendry,kolendra
Bazylia świeża|warz|szt.|1|doniczka|świeża bazylia,listki bazylii,liście bazylii,bazylia
Bazylia tajska|warz|pęcz.|1|pęczek|tajska bazylia
Mięta świeża|warz|pęcz.|1|pęczek / doniczka|świeża mięta,listki mięty,liście mięty,mięta
Tymianek świeży|warz|szt.|1|doniczka|świeży tymianek,gałązka tymianku,gałązki tymianku
Rozmaryn świeży|warz|szt.|1|doniczka|świeży rozmaryn,gałązka rozmarynu,gałązki rozmarynu
Cytryna|warz|szt.|1|szt.|sok z cytryny,skórka z cytryny,cytryny
Limonka|warz|szt.|1|szt.|sok z limonki,skórka z limonki,limonki
Pomarańcza|warz|szt.|1|szt.|sok z pomarańczy,pomarańcze
Mandarynki|warz|szt.|1|szt.|mandarynka
Grejpfrut|warz|szt.|1|szt.|
Banany|warz|szt.|1|szt.|banan
Jabłka|warz|szt.|1|szt.|jabłko
Gruszki|warz|szt.|1|szt.|gruszka
Śliwki|warz|g|500|ok. 500 g|śliwka,śliwki węgierki
Brzoskwinie|warz|szt.|1|szt.|brzoskwinia
Nektarynki|warz|szt.|1|szt.|nektarynka
Winogrona|warz|g|500|ok. 500 g|winogrono
Arbuz|warz|szt.|1|szt.|
Melon|warz|szt.|1|szt.|
Mango|warz|szt.|1|szt.|
Ananas|warz|szt.|1|szt.|
Kiwi|warz|szt.|1|szt.|
Granat|warz|szt.|1|szt.|pestki granatu,ziarna granatu
Truskawki|warz|g|250|opak. 250 g|truskawka
Maliny|warz|g|125|opak. 125 g|malina
Borówki|warz|g|125|opak. 125 g|borówka amerykańska,borówki amerykańskie
Truskawki mrożone|mroz|g|450|opak. 450 g|mrożone truskawki
Maliny mrożone|mroz|g|300|opak. 300 g|mrożone maliny
Jagody mrożone|mroz|g|400|opak. 400 g|mrożone jagody,jagody
Owoce leśne mrożone|mroz|g|450|opak. 450 g|mrożone owoce leśne,mieszanka owoców leśnych
Kiełki fasoli mung|konw|g|150|opak. 150 g|kiełki mung,kiełki fasoli,kiełki
Tofu|nab|g|180|kostka 180 g|tofu naturalne
Tofu wędzone|nab|g|180|kostka 180 g|wędzone tofu
Chleb|piecz|szt.|1|bochenek|kromka chleba,kromki chleba,pieczywo
Chleb żytni|piecz|szt.|1|bochenek|żytni chleb,chleb razowy
Chleb tostowy|piecz|szt.|1|opak.|pieczywo tostowe,kromki chleba tostowego
Bagietka|piecz|szt.|1|szt.|bagietki
Bułki|piecz|szt.|1|szt.|bułka,kajzerka,kajzerki
Bułki do burgerów|piecz|szt.|4|opak. 4 szt.|bułka do burgera,bułki hamburgerowe
Tortilla|piecz|szt.|6|opak. 6 szt.|tortille,placki tortilla,placek tortilla,wrapy
Chlebek naan|piecz|szt.|2|opak. 2 szt.|naan,chlebki naan
Pita|piecz|szt.|4|opak. 4 szt.|chlebek pita,chlebki pita
Mleko|nab|ml|1000|karton 1 l|mleko krowie
Masło|nab|g|200|kostka 200 g|masło ekstra
Masło klarowane (ghee)|nab|g|250|słoik 250 g|ghee,masło klarowane,klarowane masło
Jajka|nab|szt.|10|opak. 10 szt.|jajko,jaja,jajo,żółtko,żółtka,białko jajka,białka jajek,żółtko jajka,żółtka jajek
Śmietana 18%|nab|g|200|kubek 200 g|kwaśna śmietana,śmietana,śmietana kwaśna
Śmietana 12%|nab|g|200|kubek 200 g|
Śmietanka 30%|nab|g|200|kubek 200 g|śmietanka kremówka,śmietana 30%,śmietana 36%,śmietanka 36%,śmietanka,kremówka,śmietana kremówka,słodka śmietanka
Jogurt naturalny|nab|g|400|kubek 400 g|jogurt
Jogurt grecki|nab|g|400|kubek 400 g|jogurt typu greckiego
Skyr naturalny|nab|g|150|kubek 150 g|skyr
Kefir|nab|ml|400|butelka 400 ml|
Maślanka|nab|ml|500|butelka 500 ml|maślanka naturalna
Twaróg półtłusty|nab|g|250|kostka 250 g|twaróg,ser biały,biały ser
Twaróg chudy|nab|g|200|opak. 200 g|chudy twaróg
Twaróg tłusty|nab|g|250|kostka 250 g|tłusty twaróg
Twaróg sernikowy (wiaderko)|nab|g|1000|wiaderko 1 kg|twaróg sernikowy,twaróg z wiaderka,ser na sernik,twaróg mielony
Serek śmietankowy|nab|g|200|opak. 200 g|serek kremowy,serek kanapkowy,philadelphia,ser śmietankowy
Serek wiejski|nab|g|200|kubek 200 g|
Mascarpone|nab|g|250|opak. 250 g|ser mascarpone,serek mascarpone
Ricotta|nab|g|250|opak. 250 g|ser ricotta
Mozzarella|nab|g|125|kulka 125 g|ser mozzarella,kulka mozzarelli
Mozzarella tarta|nab|g|150|opak. 150 g|tarta mozzarella
Burrata|nab|szt.|1|szt.|
Feta|nab|g|200|kostka 200 g|ser feta
Halloumi|nab|g|200|opak. 200 g|ser halloumi
Parmezan|nab|g|100|opak. 100 g|ser parmezan,parmigiano,parmigiano reggiano,ser parmigiano reggiano,parmezan reggiano,tarty parmezan,grana padano,parmesan
Ser żółty (gouda)|nab|g|150|opak. 150 g|ser żółty,gouda,ser gouda,żółty ser,tarty ser żółty
Ser cheddar|nab|g|150|opak. 150 g|cheddar
Ser ementaler|nab|g|200|opak. 200 g|ementaler,emmentaler
Ser camembert|nab|g|120|opak. 120 g|camembert
Ser pleśniowy|nab|g|100|opak. 100 g|ser z niebieską pleśnią,gorgonzola,ser lazur,ser pleśniowy niebieski
Ser kozi|nab|g|150|opak. 150 g|kozi ser
Drożdże świeże|nab|g|100|kostka 100 g|świeże drożdże,drożdże
Drożdże suche|sucho|g|7|saszetka 7 g|suche drożdże,drożdże instant,suszone drożdże
Ciasto francuskie|nab|szt.|1|opak.|arkusz ciasta francuskiego
Filet z kurczaka|mieso|g|500|tacka ok. 500 g|pierś z kurczaka,piersi z kurczaka,filety z kurczaka,filet z piersi kurczaka,pierś kurczaka,polędwiczki z kurczaka,kurczak
Podudzia z kurczaka|mieso|g|1000|tacka ok. 1 kg|udka z kurczaka,udko z kurczaka,podudzie z kurczaka,pałki z kurczaka
Udziec z kurczaka bez kości|mieso|g|500|tacka ok. 500 g|filet z udka kurczaka,mięso z udek kurczaka
Skrzydełka z kurczaka|mieso|g|1000|tacka ok. 1 kg|skrzydełka
Kurczak cały|mieso|szt.|1|szt.|cały kurczak
Filet z indyka|mieso|g|500|tacka ok. 500 g|pierś z indyka,filet z piersi indyka,indyk,mięso z indyka
Mięso mielone wołowo-wieprzowe|mieso|g|500|opak. 500 g|mięso mielone,mielone mięso,mielone wołowo-wieprzowe,mięso mielone wieprzowo-wołowe
Mięso mielone wołowe|mieso|g|500|opak. 500 g|mielona wołowina,mielone wołowe,wołowina mielona
Mięso mielone wieprzowe|mieso|g|500|opak. 500 g|mielona wieprzowina,mielone wieprzowe
Mięso mielone z indyka|mieso|g|500|opak. 500 g|mielone z indyka,mielony indyk
Schab|mieso|g|1000|ok. 1 kg|schab bez kości,schab wieprzowy,schab środkowy,schab środkowy bez kości
Karkówka|mieso|g|1000|ok. 1 kg|karkówka wieprzowa
Polędwiczka wieprzowa|mieso|g|500|szt. ok. 500 g|polędwiczki wieprzowe,polędwica wieprzowa
Łopatka wieprzowa|mieso|g|1000|ok. 1 kg|łopatka
Boczek|mieso|g|150|opak. 150 g|boczek wędzony,wędzony boczek,plastry boczku,boczek surowy
Pancetta|mieso|g|100|opak. 100 g|guanciale
Wołowina gulaszowa|mieso|g|500|opak. 500 g|wołowina na gulasz,wołowina,gulasz wołowy
Rostbef|mieso|g|500|ok. 500 g|antrykot,stek wołowy,steki wołowe
Kiełbasa|mieso|g|500|opak. 500 g|kiełbasa śląska,kiełbasa wiejska
Chorizo|mieso|g|100|opak. 100 g|kiełbasa chorizo
Parówki|mieso|g|250|opak. 250 g|parówka
Kabanosy|mieso|g|100|opak. 100 g|kabanos
Szynka w plastrach|mieso|g|100|opak. 100 g|szynka,plastry szynki,szynka konserwowa
Szynka parmeńska|mieso|g|80|opak. 80 g|prosciutto,szynka dojrzewająca,szynka szwarcwaldzka
Salami w plastrach|mieso|g|100|opak. 100 g|salami,pepperoni
Łosoś świeży|mieso|g|300|filet ok. 300 g|filet z łososia,łosoś,filety z łososia,łosoś filet
Łosoś wędzony|mieso|g|100|opak. 100 g|wędzony łosoś
Dorsz|mieso|g|400|filet ok. 400 g|filet z dorsza,filety z dorsza
Pstrąg|mieso|szt.|1|szt.|
Krewetki mrożone|mroz|g|250|opak. 250 g|krewetki,krewetka,krewetki tygrysie,mrożone krewetki
Śledzie|mieso|g|250|opak. 250 g|śledź,filety śledziowe,filety śledziowe matjas,śledzie matjas,matjasy,śledzie w oleju,śledzie w zalewie octowej,śledzie solone
Makrela wędzona|mieso|g|250|ok. 250 g|makrela,wędzona makrela
Ryba mrożona|mroz|g|400|opak. 400 g|filet z mintaja,mintaj,miruna,filet rybny
Tuńczyk w puszce|konw|g|160|puszka 160 g|tuńczyk,tuńczyk w sosie własnym,tuńczyk w oleju,puszka tuńczyka
Groszek mrożony|mroz|g|450|opak. 450 g|mrożony groszek,groszek zielony,zielony groszek
Warzywa na patelnię|mroz|g|450|opak. 450 g|mieszanka warzyw,mrożone warzywa,mieszanka warzywna
Włoszczyzna|warz|szt.|1|pęczek|pęczek włoszczyzny
Frytki|mroz|g|750|opak. 750 g|frytki mrożone
Lody waniliowe|mroz|ml|900|opak. 900 ml|gałka lodów,lody
Makaron spaghetti|sucho|g|500|opak. 500 g|spaghetti
Makaron penne|sucho|g|500|opak. 500 g|penne,makaron pióra,makaron
Makaron fusilli|sucho|g|500|opak. 500 g|makaron świderki,świderki,fusilli
Makaron uszka|sucho|g|250|opak. 250 g|uszka
Makaron tagliatelle|sucho|g|500|opak. 500 g|tagliatelle,makaron wstążki
Makaron lasagne|sucho|g|500|opak. 500 g|płaty lasagne,płaty lasagni,makaron do lasagne,płaty makaronu lasagne
Makaron ryżowy|sucho|g|200|opak. 200 g|nitki ryżowe,makaron ryżowy wstążki
Makaron ramen|sucho|g|200|opak. 200 g|makaron do ramenu
Makaron chow mein|sucho|g|250|opak. 250 g|makaron mie,makaron chiński,makaron jajeczny
Makaron udon|sucho|g|200|opak. 200 g|udon
Makaron soba|sucho|g|250|opak. 250 g|soba
Kuskus|sucho|g|400|opak. 400 g|kasza kuskus,couscous
Ryż|sucho|g|400|opak. 400 g|ryż biały,ryż długoziarnisty
Ryż basmati|sucho|g|400|opak. 400 g|basmati
Ryż jaśminowy|sucho|g|400|opak. 400 g|
Ryż brązowy|sucho|g|400|opak. 400 g|brązowy ryż
Ryż arborio|sucho|g|400|opak. 400 g|ryż do risotto,arborio
Ryż do sushi|sucho|g|400|opak. 400 g|
Kasza gryczana|sucho|g|400|opak. 400 g|gryka
Kasza jaglana|sucho|g|400|opak. 400 g|jaglanka
Kasza bulgur|sucho|g|400|opak. 400 g|bulgur
Kasza pęczak|sucho|g|400|opak. 400 g|pęczak,kasza jęczmienna
Kasza manna|sucho|g|500|opak. 500 g|semolina
Komosa ryżowa|sucho|g|250|opak. 250 g|quinoa
Płatki owsiane|sucho|g|500|opak. 500 g|płatki górskie,owsiane płatki
Mąka pszenna|sucho|g|1000|paczka 1 kg|mąka,mąka tortowa,mąka pszenna tortowa,mąka uniwersalna
Mąka pszenna pełnoziarnista|sucho|g|1000|paczka 1 kg|mąka pełnoziarnista,mąka graham
Mąka orkiszowa|sucho|g|500|paczka 500 g|
Mąka żytnia|sucho|g|500|paczka 500 g|
Mąka kukurydziana|sucho|g|500|paczka 500 g|
Mąka migdałowa|sucho|g|200|opak. 200 g|zmielone migdały,migdały mielone
Mąka ziemniaczana|sucho|g|500|paczka 500 g|skrobia ziemniaczana,skrobia
Skrobia kukurydziana|sucho|g|200|opak. 200 g|mączka kukurydziana,maizena
Bułka tarta|sucho|g|500|opak. 500 g|
Panko|sucho|g|200|opak. 200 g|panierka panko
*Cukier|sucho|g|1000|paczka 1 kg|cukier biały,cukier kryształ,drobny cukier
Cukier trzcinowy brązowy|sucho|g|500|opak. 500 g|cukier trzcinowy,cukier brązowy,brązowy cukier
Cukier puder|sucho|g|400|opak. 400 g|
Cukier waniliowy|sucho|szt.|1|saszetka|cukier wanilinowy,ekstrakt waniliowy,ekstrakt z wanilii,laska wanilii,wanilia
Erytrytol|sucho|g|250|opak. 250 g|erytrol
Ksylitol|sucho|g|250|opak. 250 g|
Proszek do pieczenia|sosy|szt.|1|opak.|
Soda oczyszczona|sosy|szt.|1|opak.|soda
Żelatyna|sucho|g|20|opak. 20 g|
Kakao ciemne|sucho|g|200|opak. 200 g|kakao,gorzkie kakao,kakao gorzkie
Czekolada gorzka|sucho|g|100|tabliczka 100 g|gorzka czekolada,ciemna czekolada,czekolada deserowa
Czekolada mleczna|sucho|g|100|tabliczka 100 g|mleczna czekolada
Czekolada biała|sucho|g|100|tabliczka 100 g|biała czekolada
Herbatniki|sucho|g|200|opak. 200 g|ciastka maślane,ciastka digestive,digestive
Biszkopty|sucho|g|200|opak. 200 g|podłużne biszkopty,savoiardi
Pomidory krojone|konw|g|400|puszka 400 g|pomidory z puszki,pomidory w puszce,krojone pomidory,puszka pomidorów,pomidory pelati,pelati
Passata pomidorowa|konw|g|500|karton 500 g|passata,przecier pomidorowy,passata z pomidorów
Koncentrat pomidorowy|konw|g|200|opak. 200 g|przecier koncentrat
Suszone pomidory|konw|g|280|słoik 280 g|pomidory suszone,pomidory suszone w oleju
Ciecierzyca z puszki|konw|g|400|puszka 400 g|ciecierzyca,cieciorka,ciecierzyca w puszce
Fasola czerwona|konw|g|400|puszka 400 g|czerwona fasola,fasola czerwona kidney,fasola kidney
Fasola biała|konw|g|400|puszka 400 g|biała fasola,fasola
Fasola czarna|konw|g|400|puszka 400 g|czarna fasola
Soczewica czerwona|sucho|g|400|opak. 400 g|czerwona soczewica
Soczewica zielona|sucho|g|400|opak. 400 g|zielona soczewica,soczewica
Soczewica z puszki|konw|g|400|puszka 400 g|soczewica w puszce,soczewica konserwowa
Kukurydza z puszki|konw|g|340|puszka 340 g|kukurydza,kukurydza konserwowa,puszka kukurydzy
Groszek konserwowy|konw|g|400|puszka 400 g|groszek z puszki
Mleczko kokosowe|konw|ml|400|puszka 400 ml|mleko kokosowe,śmietanka kokosowa
Ogórki kiszone|konw|szt.|1|słoik|ogórek kiszony,kiszone ogórki
Ogórki konserwowe|konw|szt.|1|słoik|ogórek konserwowy,korniszony
Oliwki czarne|konw|g|150|słoik 150 g|czarne oliwki,oliwki,oliwki kalamata
Oliwki zielone|konw|g|150|słoik 150 g|zielone oliwki
Kapary|konw|g|100|słoik 100 g|
Pędy bambusa|konw|g|227|puszka 227 g|
Masa kajmakowa|konw|g|500|puszka 500 g|kajmak,masa krówkowa
Ananas z puszki|konw|g|565|puszka 565 g|ananas w puszce
Brzoskwinie z puszki|konw|g|820|puszka 820 g|brzoskwinie w syropie
Pesto zielone|sosy|g|190|słoik 190 g|pesto,pesto bazyliowe
Pesto czerwone|sosy|g|190|słoik 190 g|
Hummus|got|g|200|opak. 200 g|
*Olej roślinny|sosy|ml|1000|butelka 1 l|olej,olej rzepakowy,olej słonecznikowy,olej kokosowy do smażenia
*Oliwa z oliwek|sosy|ml|500|butelka 500 ml|oliwa,oliwa extra virgin
Olej sezamowy|sosy|ml|150|butelka 150 ml|
Olej kokosowy|sosy|g|200|słoik 200 g|
Ocet balsamiczny|sosy|ml|250|butelka 250 ml|balsamico
Ocet balsamiczny biały|sosy|ml|250|butelka 250 ml|biały ocet balsamiczny
Ocet winny|sosy|ml|500|butelka 500 ml|ocet z białego wina,ocet z czerwonego wina,ocet winny biały
Ocet jabłkowy|sosy|ml|500|butelka 500 ml|
Ocet ryżowy|sosy|ml|150|butelka 150 ml|
Ocet spirytusowy|sosy|ml|500|butelka 500 ml|ocet
Sos sojowy|sosy|ml|250|butelka 250 ml|sos sojowy jasny,sos sojowy ciemny
Sos rybny|sosy|ml|200|butelka 200 ml|
Sos ostrygowy|sosy|ml|150|butelka 150 ml|
Sos teriyaki|sosy|ml|150|butelka 150 ml|teriyaki
Sos hoisin|sosy|ml|150|butelka 150 ml|
Sos Sriracha|sosy|ml|180|butelka 180 ml|sriracha
Sos Worcestershire|sosy|ml|250|butelka 250 ml|worcestershire,sos worcester
Sos słodko-kwaśny|sosy|ml|300|butelka 300 ml|sos sweet chili,słodki sos chili
Tabasco|sosy|ml|57|butelka 57 ml|ostry sos
Mirin|sosy|ml|150|butelka 150 ml|
Gochujang|sosy|g|200|słoik 200 g|pasta gochujang
Pasta miso|sosy|g|150|opak. 150 g|miso
Pasta curry czerwona|sosy|g|50|opak. 50 g|czerwona pasta curry
Pasta curry zielona|sosy|g|50|opak. 50 g|zielona pasta curry
Pasta curry żółta|sosy|g|50|opak. 50 g|żółta pasta curry
Pasta tikka masala|sosy|g|165|słoik 165 g|
Pasta Tom Yum|sosy|g|50|opak. 50 g|
Pasta harissa|sosy|g|90|słoik 90 g|harissa
Pasta sezamowa tahini|sosy|g|250|słoik 250 g|tahini,pasta tahini,tahina
Ketchup|sosy|szt.|1|butelka|
Majonez|sosy|g|300|słoik 300 g|
Musztarda|sosy|g|180|słoik 180 g|musztarda sarepska
Musztarda dijon|sosy|g|180|słoik 180 g|musztarda dijońska
Musztarda francuska (z ziarnami)|sosy|g|180|słoik 180 g|musztarda francuska,musztarda z ziarnami,musztarda gruboziarnista
Chrzan|sosy|g|180|słoik 180 g|
Bulion w kostkach|sosy|szt.|12|opak. 12 kostek|kostka rosołowa,kostka bulionowa,bulion warzywny,bulion drobiowy,bulion wołowy,bulion,rosół,wywar warzywny
Miód|sniad|g|350|słoik 350 g|
Syrop klonowy|sniad|ml|250|butelka 250 ml|
Masło orzechowe|sniad|g|350|słoik 350 g|
Dżem|sniad|g|280|słoik 280 g|konfitura,dżem truskawkowy,powidła
Orzechy włoskie|sniad|g|100|opak. 100 g|orzech włoski
Orzechy nerkowca|sniad|g|100|opak. 100 g|nerkowce,orzechy nerkowce
Orzechy laskowe|sniad|g|100|opak. 100 g|
Orzechy pekan|sniad|g|100|opak. 100 g|pekany
Orzeszki ziemne niesolone|sniad|g|200|opak. 200 g|orzeszki ziemne,orzechy ziemne,orzeszki arachidowe,fistaszki
Pistacje łuskane niesolone|sniad|g|200|opak. 200 g|pistacje
Orzeszki piniowe|sniad|g|50|opak. 50 g|pinioli,orzechy piniowe,pestki pinii
Migdały|sniad|g|100|opak. 100 g|migdały całe
Płatki migdałów|sniad|g|100|opak. 100 g|migdały w płatkach,płatki migdałowe
Wiórki kokosowe|sniad|g|100|opak. 100 g|
Pestki słonecznika|sniad|g|100|opak. 100 g|ziarna słonecznika,słonecznik
Pestki dyni|sniad|g|100|opak. 100 g|
Siemię lniane|sniad|g|200|opak. 200 g|
Nasiona chia|sniad|g|200|opak. 200 g|chia
Sezam (ziarna)|sosy|szt.|1|opak.|sezam,ziarna sezamu,nasiona sezamu,biały sezam
Rodzynki|sniad|g|100|opak. 100 g|
Żurawina suszona|sniad|g|100|opak. 100 g|suszona żurawina,żurawina
Daktyle|sniad|g|200|opak. 200 g|suszone daktyle
Morele suszone|sniad|g|200|opak. 200 g|suszone morele
*Sól|sosy|szt.|1|opak.|sól morska,sól himalajska,sól do smaku
*Pieprz czarny mielony|sosy|szt.|1|opak.|pieprz,pieprz czarny,świeżo mielony pieprz,czarny pieprz,pieprz mielony
Pieprz cayenne|sosy|szt.|1|opak.|
Papryka słodka mielona|sosy|szt.|1|opak.|słodka papryka,papryka słodka,słodka papryka mielona,papryka mielona,papryka w proszku
Papryka ostra mielona|sosy|szt.|1|opak.|ostra papryka,papryka ostra
Papryka wędzona mielona|sosy|szt.|1|opak.|wędzona papryka,papryka wędzona
Płatki chili|sosy|szt.|1|opak.|chili w płatkach,suszone chili,chili mielone,chilli
Kurkuma mielona|sosy|szt.|1|opak.|kurkuma
Kumin mielony|sosy|szt.|1|opak.|kumin,kmin rzymski,kuminu,kmin rzymski mielony
Kminek|sosy|szt.|1|opak.|
Kolendra mielona|sosy|szt.|1|opak.|mielona kolendra,nasiona kolendry
Imbir mielony|sosy|szt.|1|opak.|mielony imbir,imbir w proszku,imbir sypany
Cynamon mielony|sosy|szt.|1|opak.|cynamon,laska cynamonu
Kardamon mielony|sosy|szt.|1|opak.|kardamon
Gałka muszkatołowa|sosy|szt.|1|opak.|
Goździki|sosy|szt.|1|opak.|
Anyż gwiaździsty|sosy|szt.|1|opak.|
Curry w proszku|sosy|szt.|1|opak.|curry,przyprawa curry,curry w proszku łagodne
Garam masala|sosy|szt.|1|opak.|
Czosnek granulowany|sosy|szt.|1|opak.|granulowany czosnek,czosnek w proszku
Cebula w proszku|sosy|szt.|1|opak.|cebula granulowana
Oregano|sosy|szt.|1|opak.|suszone oregano
Bazylia suszona|sosy|szt.|1|opak.|suszona bazylia
Tymianek|sosy|szt.|1|opak.|suszony tymianek,tymianek suszony
Rozmaryn|sosy|szt.|1|opak.|suszony rozmaryn
Majeranek|sosy|szt.|1|opak.|suszony majeranek
Zioła prowansalskie|sosy|szt.|1|opak.|zioła włoskie,suszone zioła
Natka pietruszki suszona|sosy|szt.|1|opak.|suszona natka pietruszki,pietruszka suszona
Liść laurowy|sosy|szt.|1|opak.|liście laurowe,listek laurowy,listki laurowe
Ziele angielskie|sosy|szt.|1|opak.|
Szafran|sosy|szt.|1|opak.|
Przyprawa do kurczaka|sosy|szt.|1|opak.|
Przyprawa do gyrosa|sosy|szt.|1|opak.|przyprawa gyros
Liście limonki kaffir|warz|szt.|10|opak. ok. 10 szt.|limonka kaffir,liść limonki kaffir
Nori (arkusze)|sosy|szt.|10|opak. 10 arkuszy|nori,arkusze nori,glony nori
Mleko owsiane|napoje|ml|1000|karton 1 l|napój owsiany
Mleko sojowe|napoje|ml|1000|karton 1 l|napój sojowy
Mleko migdałowe|napoje|ml|1000|karton 1 l|napój migdałowy
Wino białe|napoje|ml|750|butelka 750 ml|białe wino,wino białe wytrawne,wytrawne białe wino
Wino czerwone|napoje|ml|750|butelka 750 ml|czerwone wino,wino czerwone wytrawne
Piwo|napoje|ml|500|puszka 500 ml|
Coca cola|napoje|szt.|1|butelka|cola,coca-cola
Woda mineralna|napoje|ml|1500|butelka 1,5 l|woda gazowana
Kawa|napoje|szt.|1|opak.|espresso,kawa mielona,zaparzona kawa
Krem pistacjowy|sniad|szt.|1|słoik|pasta pistacjowa
Białko w proszku|sniad|szt.|1|opak.|odżywka białkowa
Gyoza|got|szt.|1|opak.|pierożki gyoza
Ręczniki papierowe|dom|szt.|1|opak.|ręcznik papierowy
Papier toaletowy|dom|szt.|1|opak.|
Płyn do mycia naczyń|dom|szt.|1|butelka|płyn do naczyń
Płyn do prania|dom|szt.|1|butelka|żel do prania
Szampon|dom|szt.|1|butelka|
Pasta do zębów|dom|szt.|1|tuba|
Papier do pieczenia|dom|szt.|1|rolka|
Folia aluminiowa|dom|szt.|1|rolka|`;
