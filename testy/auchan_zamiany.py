# Koszyk Auchan, zamiany, promocje i słaby zasięg: przekazanie listy z Planera i skrypt na atrapie sklepu (testy/sklep.html). Prawdziwego sklepu nie dotyka.
import os,json,base64,subprocess,time
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8143','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
bad=0;J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;SK=open(T+'/sklep.html').read()
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,x)
def kod(it,t='1'):return 'planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':t,'i':it}).encode()).decode().rstrip('=')
IT=[['p_banan','Banany',6,'szt.',6,'6 szt.',1],['p_jajka','Jajka',14,'szt.',2,'2 × opak. 10 szt.',10],['p_mleczko_kok','Mleczko kokosowe',800,'ml',2,'2 × puszka 400 ml',400],['p_cebula','Cebula',6,'szt.',6,'6 szt.',1],['p_marchew','Marchewka',14,'szt.',14,'14 szt. · potrzeba',1],['p_filet','Filet z kurczaka',900,'g',2,'2 × tacka ok. 500 g',500],['p_smietana30','Śmietanka 30%',200,'g',1,'1 × kubek 200 g',200],['p_mleko','Mleko',1000,'ml',1,'1 × karton 1 l',1000],['p_ramb','Rambutan',2,'szt.',2,'2 szt.',1],['p_jogurt_kozi','Jogurt grecki zwykły',700,'g',2,'2 × kubek 400 g',400],['p_czosnek','Czosnek',10,'ząbków',1,'1 × główka',10],['x_1','Świeczki <b>x</b>',0,'',1,'']]
OCZ={'00399564':1,'00706845':2,'00670209':2,'00297778':1,'00294562':2,'00371015':2,'00606871':1,'00781532':1,'00666666':1,'00777778':2}
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def sklep(ss={},tryb='dark'):
    c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,color_scheme=tryb,service_workers='block')
    c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK))
    c.add_init_script('if(!sessionStorage.on){sessionStorage.on=1;'+''.join(f"sessionStorage['{k}']='{v}';" for k,v in ss.items())+'}document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})')
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));return g
  Q=lambda g,s:g.locator('#planer-auchan '+s);kos=lambda g:json.loads(g.evaluate("sessionStorage.b||'{}'"));tx=lambda g:Q(g,'.p').inner_text()
  got=lambda g,t=120000:g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=t)
  # sklep gubi kliknięcie (24.12: cytryny i ketchup na słabym zasięgu): druga próba na końcu, a gdy i ona zawiedzie, uczciwy opis
  TRZ=[IT[2],IT[6],IT[3]]
  g=sklep({'gubi':'00606871'});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('zgubione kliknięcie: dodane za drugim razem, bez dubla',kos(g)=={'00670209':2,'00606871':1,'00297778':1} and 'Dodane: 3 z 3' in tx(g),(kos(g),tx(g)[:200]))
  g=sklep({'gluchy':'00606871'});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('sklep nie potwierdza: opis i właściwy produkt w podpowiedzi','sklep nie potwierdził dodania' in tx(g) and 'Łaciata' in tx(g) and 'Dodane: 2 z 3' in tx(g),tx(g)[:300])
  # „Możesz taniej”: propozycje i zamiana jednym dotknięciem
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_feta','Feta',30,'g',1,'1 × kostka 200 g',200,'nab'],['p_filet','Filet z kurczaka',1100,'g',3,'3 × tacka ok. 500 g',500,'mieso'],['p_maslo','Masło',150,'g',1,'1 × kostka 200 g',200,'nab']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);k=kos(g);x=tx(g);ok('taniej: sekcja z kwotą','Możesz taniej (2) · do 30,60 zł' in x and 'Na zapas w dobrej cenie (1)' in x and k=={'00088692':1,'00371015':3,'00900001':1},(k,x[:600]));g.wait_for_timeout(200);g.screenshot(path=O+'/au_taniej.png')
  Q(g,'li:has-text("taniej o 12,11") [data-a=tan]').click();got(g);k=kos(g);ok('  feta zamieniona, stara usunięta',k=={'00082902':1,'00371015':3,'00900001':1} and 'Możesz taniej (1)' in tx(g),(k,tx(g)[:300]))
  Q(g,'li:has-text("taniej o 18,49") [data-a=tan]').click();got(g);k=kos(g);ok('  jedna tacka mniej',k.get('00371015')==2 and 'Możesz taniej' not in tx(g),(k,tx(g)[:300]))
  Q(g,'summary:has-text("Na zapas")').click();Q(g,'li:has-text("2+1") [data-a=tan]').click();got(g);k=kos(g);ok('  masło 2+1 zamiast jednego',k=={'00082902':1,'00371015':2,'00900002':3},k);W=json.loads(g.evaluate("localStorage['planer.wybory']||'{}'"));ok('  żadna propozycja nie staje się stałym wyborem',not W,W)
  # produkt był w koszyku wcześniej: „jedna mniej” naprawdę zmniejsza
  g=sklep({'b':'{"00371015":1}'});g.goto('https://zakupy.auchan.pl/#'+kod([['p_filet','Filet z kurczaka',1100,'g',3,'3 × tacka ok. 500 g',500,'mieso']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);Q(g,'[data-a=tan]').click();got(g);ok('  jedna mniej, gdy coś już było w koszyku',kos(g)=={'00371015':2},kos(g))
  # stop po pierwszej sztuce, wznowienie, zamiana: stary produkt znika w całości
  g=sklep({'slow':500});g.goto('https://zakupy.auchan.pl/#'+kod([['p_feta','Feta',600,'g',3,'3 × kostka 200 g',200,'nab']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_function("JSON.parse(sessionStorage.b||'{}')['00088692']>=1",timeout=20000);Q(g,'[data-a=stop]').click();g.wait_for_timeout(3500);Q(g,'[data-a=auto]').click();got(g);k=kos(g);Q(g,'[data-a=tan]').first.click();got(g);ok('  stop, wznowienie i zamiana: nic nie zostaje',k.get('00088692')==4 and '00088692' not in kos(g),(k,kos(g)))
  # sklep potwierdza po 10 s: druga próba nie dubluje, a zamiana i tak usuwa stary produkt
  g=sklep({'spozni':'00606871'});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);k=kos(g);ok('spóźnione potwierdzenie: bez dubla',k=={'00670209':2,'00606871':1,'00297778':1},k)
  Q(g,'summary').click();Q(g,'li:has-text("Śmietanka 30%") [data-a=swap]').click();Q(g,'[data-a=pick][data-i="00522523"]').wait_for(timeout=15000);Q(g,'[data-a=pick][data-i="00522523"]').click();got(g);k=kos(g);ok('  zamiana po spóźnionym usuwa stary','00606871' not in k and k.get('00522523')==1,k)
  # zamiana po zmianie frazy: starego nie ma w nowych wynikach, a i tak ma zniknąć z koszyka (24.12: zostały dwie paczki orzeszków)
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([IT[6]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);Q(g,'summary').click();Q(g,'[data-a=swap]').click();Q(g,'[data-a=pick]').first.wait_for(timeout=15000);Q(g,'form input').fill('jogurt');Q(g,'form button').click();Q(g,'[data-a=pick][data-i="00777778"]').wait_for(timeout=15000);Q(g,'[data-a=pick][data-i="00777778"]').click();got(g);k=kos(g);ok('zamiana z inną frazą usuwa poprzedni','00606871' not in k and k.get('00777778') and 'Usuń w koszyku' not in tx(g),(k,tx(g)[:200]))
  # telefon rysuje karty z opóźnieniem, a tańszy krem jest ósmy (koszyk z 24.12: wzięty pierwszy z brzegu za 28,49)
  g=sklep({'rys':500});g.goto('https://zakupy.auchan.pl/#'+kod([['p_krem_pist','Krem pistacjowy',0,'szt.',1,'1 × słoik',1,'sniad']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('wolne rysowanie: widzi całą listę i bierze tańszy',kos(g)=={'00950009':1},kos(g))
  # ocet: wybór z drugiego, krótszego wyszukiwania i z pierwszego
  OC=[['p_ocet_balsam','Ocet balsamiczny biały',0,'szt.',1,'1 × butelka',1,'sosy']]
  for i in('00960002','00960001'):
    g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod(OC));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);Q(g,'[data-a=swap]').first.click();Q(g,'[data-a=pick][data-i="'+i+'"]').wait_for(timeout=20000);n=Q(g,'[data-a=pick]').count();Q(g,'[data-a=pick][data-i="'+i+'"]').click();got(g);ok('ocet do wyboru: oba wyszukiwania widoczne i dodaje '+i,n==2 and kos(g)=={i:1} and 'nie potwierdził' not in tx(g),(n,kos(g),tx(g)[:200]))
  Q(g,'[data-a=min]').click();bx=Q(g,'.f').bounding_box();ok('zwinięty panel: wąski uchwyt z boku, dół ekranu wolny',bx['x']==0 and bx['width']<=44 and bx['y']+bx['height']<600,bx);g.screenshot(path=O+'/au8.png')
  g.reload();g.wait_for_timeout(500);Q(g,'.f').click();Q(g,'li').first.count();Q(g,'summary').click();Q(g,'[data-a=swap]').first.click();Q(g,'form').wait_for();g.wait_for_timeout(800);g.goto('https://zakupy.auchan.pl/basket');g.wait_for_timeout(500);Q(g,'.f').click();ok('po przejściu do koszyka w trakcie zamiany widać podsumowanie','Dodane: 1 z 1' in tx(g) and Q(g,'form').count()==0,tx(g)[:200])
  # sklep znika w trakcie „Dodaj”: panel się nie zawiesza
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod(OC));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);Q(g,'[data-a=swap]').first.click();Q(g,'[data-a=pick][data-i="00960001"]').wait_for(timeout=20000);g.evaluate("document.querySelector('header').remove()");Q(g,'[data-a=pick][data-i="00960001"]').click();g.wait_for_timeout(13000);ok('sklep zniknął: komunikat zamiast zawieszenia','Chwila' not in tx(g) and 'wyszukiwarki' in tx(g) and kos(g)=={},(tx(g)[:300],kos(g)))
  # „Zatrzymaj” zanim sklep pokaże kartę: nic już nie dochodzi
  g=sklep({'rys':900});g.goto('https://zakupy.auchan.pl/#'+kod([['p_krem_pist','Krem pistacjowy',0,'szt.',1,'1 × słoik',1,'sniad']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_timeout(5500);Q(g,'[data-a=stop]').click();k0=kos(g);g.wait_for_timeout(5000);ok('po „Zatrzymaj” nic nie dochodzi do koszyka',kos(g)==k0,(k0,kos(g)))
  # ręczny wybór drogiego: nie twierdzi, że taniej się nie da
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_krem_pist','Krem pistacjowy',0,'szt.',1,'1 × słoik',1,'sniad']]));g.wait_for_timeout(300);Q(g,'[data-a=hand]').click();Q(g,'[data-a=pick][data-i="00950003"]').wait_for(timeout=20000);Q(g,'[data-a=pick][data-i="00950003"]').click();got(g);ok('ręczny drogi wybór: bez „nie widzę tańszej”','Nie widzę już' not in tx(g),tx(g)[:200])

  # „Poszukaj tańszych”: gotowy koszyk, droga pozycja wybrana ręcznie; samo sprawdzenie nic nie zmienia
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_krem_pist','Krem pistacjowy',0,'szt.',1,'1 × słoik',1,'sniad'],['p_feta','Feta',30,'g',1,'1 × kostka 200 g',200,'nab'],IT[2]]));g.wait_for_timeout(300);Q(g,'[data-a=hand]').click();Q(g,'[data-a=pick][data-i="00950003"]').wait_for(timeout=20000);Q(g,'[data-a=pick][data-i="00950003"]').click();Q(g,'[data-a=pick][data-i="00088692"]').wait_for(timeout=20000);Q(g,'[data-a=pick][data-i="00088692"]').click();g.wait_for_timeout(3500);Q(g,'[data-a=auto]').click();got(g);k0=kos(g);ok('przycisk „Poszukaj tańszych”',Q(g,'[data-a=scan]').count()==1,tx(g)[:300])
  Q(g,'[data-a=scan]').click();g.wait_for_timeout(1200);ok('  zasłona mówi, że szuka tańszych','tańszych zamian' in Q(g,'.z').inner_text() or 'Do zyskania' in Q(g,'.z').inner_text(),Q(g,'.w').inner_text()[:200]);g.screenshot(path=O+'/au_szuka.png');got(g);x=tx(g);ok('  koszyk bez zmian, dwie propozycje',kos(g)==k0 and 'Możesz taniej (2)' in x and '13,10 zł' in x and '12,11 zł' in x,(kos(g),k0,x[:700]));g.screenshot(path=O+'/au_szuka2.png')
  Q(g,'li:has-text("13,10") [data-a=tan]').click();got(g);ok('  zamiana jednym dotknięciem',kos(g).get('00950009')==1 and '00950003' not in kos(g),kos(g))
  ok('  wszystko porównane: bez przycisku, żeby nie męczyć sklepu',Q(g,'[data-a=scan]').count()==0,tx(g)[:300])
  # trzy sztuki wybrane ręcznie: porównuję trzy z trzema, nie z jedną
  KR=['p_krem_pist','Krem pistacjowy',0,'szt.',1,'1 × słoik',1,'sniad']
  def reczny(ss,n=1,wiecej=[]):
    g=sklep(ss);g.goto('https://zakupy.auchan.pl/#'+kod([KR]+wiecej));g.wait_for_timeout(300);Q(g,'[data-a=hand]').click();Q(g,'[data-a=pick][data-i="00950003"]').wait_for(timeout=20000)
    for _ in range(n-1):Q(g,'[data-a=more][data-i="00950003"]').click()
    Q(g,'[data-a=pick][data-i="00950003"]').click();g.wait_for_timeout(2500)
    if wiecej:Q(g,'[data-a=auto]').click()
    got(g);return g
  g=reczny({},3);k=kos(g);Q(g,'[data-a=scan]').click();got(g);x=tx(g);ok('trzy sztuki: trzy za trzy, uczciwa kwota',k=={'00950003':3} and '3 × Krem pistacjowy Emporio' in x and 'taniej o 39,30 zł' in x,(k,x[:500]));W0=g.evaluate("localStorage['planer.wybory']")
  ok('  zapamiętany wybór nietknięty','00950003' in W0,W0);Q(g,'[data-a=tan]').first.click();got(g);ok('  po zamianie nadal trzy',kos(g)=={'00950009':3},kos(g))
  # przeładowanie w połowie sprawdzania: rusza dalej samo, koszyk i wybory bez zmian
  g=reczny({},1,[IT[2],IT[6]]);k=kos(g);W0=g.evaluate("localStorage['planer.wybory']");Q(g,'[data-a=scan]').click();g.wait_for_function("!!JSON.parse(localStorage['planer.lista']).sn",timeout=30000);g.reload();got(g);x=tx(g);ok('przeładowanie w trakcie sprawdzania: kończy samo',kos(g)==k and 'taniej o 13,10' in x and Q(g,'[data-a=scan]').count()==0 and g.evaluate("localStorage['planer.wybory']")==W0,(kos(g),x[:400]))
  # po sprawdzeniu bez wyników ręczna zamiana na droższy: komunikat znika, przycisk jest
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([KR]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);a='Nie widzę tańszej' in tx(g) and Q(g,'[data-a=scan]').count()==0;Q(g,'summary').click();Q(g,'[data-a=swap]').first.click();Q(g,'[data-a=pick][data-i="00950003"]').wait_for(timeout=20000);Q(g,'[data-a=pick][data-i="00950003"]').click();got(g);x=tx(g);ok('ręczna zamiana po sprawdzeniu: bez fałszywego komunikatu',a and 'Nie widzę tańszej' not in x and 'Poszukaj tańszych' in x,(a,x[:300]))
  # ekran nie gaśnie w trakcie pracy, a potem blokada znika
  g=sklep();g.add_init_script("window.__on=0;window.__ile=0;Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request:async()=>{__on++;__ile++;return {released:false,release:async function(){this.released=true;__on--}}}}})");g.goto('https://zakupy.auchan.pl/#'+kod([KR,IT[2]]));g.wait_for_timeout(300);a=g.evaluate('__on');Q(g,'[data-a=auto]').click();g.wait_for_timeout(1500);w=g.evaluate('__on');got(g);g.wait_for_timeout(200);z=g.evaluate('[__on,__ile]');ok('ekran świeci tylko podczas pracy',a==0 and w==1 and z==[0,1],(a,w,z))
  # słaby zasięg: przy pierwszym szukaniu sklep nic nie pokazał (obie frazy), na końcu druga próba
  g=sklep({'pusto':'mlecz','pustych':2});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('puste wyniki: druga próba na końcu',kos(g)=={'00670209':2,'00606871':1,'00297778':1},(kos(g),tx(g)[:200]))
  # wartość tego, co dodane: suma z promocją na kilka sztuk, w trakcie i na końcu
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_feta','Feta',30,'g',1,'1 × kostka 200 g',200,'nab'],['p_filet','Filet z kurczaka',1100,'g',3,'3 × tacka ok. 500 g',500,'mieso']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();Q(g,'.z .m:has-text("Dodane za ok. 17,39 zł")').wait_for(timeout=30000);got(g);ok('wartość koszyka',kos(g)=={'00088692':1,'00371015':3} and 'ok. 72,86 zł' in tx(g),tx(g)[:120])
  g=reczny({});k0=kos(g);Q(g,'[data-a=scan]').click();g.wait_for_timeout(500);Q(g,'[data-a=stop]').click();g.wait_for_timeout(600);ok('„Zatrzymaj” w trakcie sprawdzania wraca do podsumowania','Dodane: 1 z 1' in tx(g) and Q(g,'[data-a=scan]').count()==1,tx(g)[:200]);g.wait_for_timeout(3000);ok('  i nic nie rusza',kos(g)==k0)
  # trzy fety wybrane ręcznie: zamiennik też w trzech sztukach
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_feta','Feta',30,'g',1,'1 × kostka 200 g',200,'nab']]));g.wait_for_timeout(300);Q(g,'[data-a=hand]').click();Q(g,'[data-a=pick][data-i="00088692"]').wait_for(timeout=20000)
  for _ in range(2):Q(g,'[data-a=more][data-i="00088692"]').click()
  Q(g,'[data-a=pick][data-i="00088692"]').click();g.wait_for_timeout(2500);got(g);Q(g,'[data-a=scan]').click();got(g);x=tx(g);ok('trzy fety po 150 g: zamiennik 2 × 270 g, nie jedna sztuka','2 × Ser Favita' in x and 'taniej o 41,61 zł' in x,x[:400])
  # Auchan blokuje (24.12, 403): koniec od razu, zero ponowień, postęp zostaje, po przeładowaniu nic samo nie rusza
  g=sklep({'blok403':2});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan .e',timeout=20000);n=g.evaluate('szukano');x=tx(g);g.wait_for_timeout(6000);ok('blokada 403: komunikat i cisza','wstrzymał na jakiś czas' in x and g.evaluate('szukano')==n and Q(g,'.z').count()==0 and Q(g,'[data-a=auto]').count()==0 and kos(g)=={'00670209':2},(x,n,kos(g)));g.screenshot(path=O+'/za5.png')
  g.evaluate("sessionStorage.removeItem('blok403')");g.reload();g.wait_for_timeout(4000);ok('  po przeładowaniu nie rusza sam',kos(g)=={'00670209':2} and Q(g,'.z').count()==0,kos(g));Q(g,'[data-a=open]').click();ok('  i radzi poczekać','poczekaj' in tx(g),tx(g)[:200]);Q(g,'[data-a=auto]').first.click();got(g);ok('  a na życzenie kończy resztę',kos(g)=={'00670209':2,'00606871':1,'00297778':1},kos(g))
  # trzy puste wyniki z rzędu: przerywa zamiast szukać dalej
  g=sklep({'pusto':'','pustych':99});g.evaluate("0");g.goto('https://zakupy.auchan.pl/#'+kod(IT[:6]));g.wait_for_timeout(300);g.evaluate("sessionStorage.pusto=' ';sessionStorage.wsz=1");Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan .e',timeout=90000);ok('puste wyniki raz za razem: przerywa','kilka razy z rzędu' in tx(g) and '2 z 6' in tx(g),tx(g)[:200])
  # odstęp między wyszukiwaniami na prawdziwym ustawieniu
  g=b.new_context(viewport={'width':393,'height':852},service_workers='block').new_page();g.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));g.add_init_script('document.addEventListener("DOMContentLoaded",()=>{window.__t=[];document.querySelector("form").addEventListener("submit",()=>__t.push(Date.now()));'+J0+'\n})');g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);tt=g.evaluate('__t');rz=[y-x for x,y in zip(tt,tt[1:])];ok('co najmniej 4 s między wyszukiwaniami',len(tt)>=3 and min(rz)>=3900,rz)
  # blokada 403 w trybie ręcznym też kończy się jasnym komunikatem
  g=sklep({'blok403':2});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=hand]').click();Q(g,'[data-a=pick]').first.wait_for(timeout=20000);Q(g,'form input').fill('jogurt');Q(g,'form button').click();g.wait_for_selector('#planer-auchan .e',timeout=30000);ok('blokada 403 w trybie ręcznym','wstrzymał na jakiś czas' in tx(g),tx(g)[:200])
  # nowa lista po blokadzie: ostrzeżenie zostaje
  g.evaluate("sessionStorage.removeItem('blok403')");g.goto('https://zakupy.auchan.pl/?x=1#'+kod(TRZ,'2'));g.wait_for_timeout(500);ok('  nowa lista nie kasuje ostrzeżenia','poczekaj' in tx(g),tx(g)[:200])
  # druga captcha: po potwierdzeniu nie rusza sam
  g=sklep({'captcha':2,'nakl':1});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.evaluate("localStorage['planer.tempo']=JSON.stringify({cap:1,ca:Date.now()})");g.reload();g.wait_for_timeout(300);Q(g,'[data-a=open]').click() if Q(g,'[data-a=open]').count() else 0;Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan .tp',timeout=30000);k=kos(g);g.click('button:has-text("Człowiek")');g.wait_for_selector('#planer-auchan .e',timeout=20000);g.wait_for_timeout(2500);ok('druga captcha: przerwa zamiast dalszego szukania','drugi raz' in tx(g) and kos(g)==k,(tx(g)[:200],kos(g)))
  # po 30 wyszukiwaniach minuta przerwy, potem dalej sam
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.evaluate("localStorage['planer.tempo']=JSON.stringify({n:29,ls:Date.now()})");g.reload();g.wait_for_timeout(300);Q(g,'[data-a=open]').click() if Q(g,'[data-a=open]').count() else 0;Q(g,'[data-a=auto]').click();Q(g,'.z .m:has-text("Minuta przerwy")').wait_for(timeout=20000);got(g);ok('przerwa po 30 wyszukiwaniach i dalej sam',kos(g)=={'00670209':2,'00606871':1,'00297778':1},kos(g))
  # podgląd w trakcie i raport: co weszło, czego brak i dlaczego, bez żadnego wyszukiwania
  g=sklep();g.context.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl');g.goto('https://zakupy.auchan.pl/#'+kod(TRZ+[IT[8]]));g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.res={p_mleczko_kok:{g:2,q:2,s:'ok',id:'00670209',n:'Mleczko',pr:'5,00',tn:[]},p_ramb:{s:'brak',al:[]}};localStorage['planer.lista']=JSON.stringify(l)}");g.reload();g.wait_for_timeout(400);Q(g,'[data-a=open]').click();n=g.evaluate('window.szukano||0');Q(g,'[data-a=sum]').click();x=tx(g);Q(g,'[data-a=rep]').click();g.wait_for_timeout(400);y=g.evaluate('navigator.clipboard.readText()')
  ok('raport w połowie listy','Dodane: 1 z 4' in x and 'Mleczko ×2 (5,00 zł)' in y and 'Rambutan' in y and 'BRAK' in y and y.count('jeszcze nie szukane')==2 and 'Raport skopiowany' in tx(g) and g.evaluate('window.szukano||0')==n,(x[:300],y));g.screenshot(path=O+'/au_rap.png')
  ok('  koszyk ze starszej wersji: bez zbędnego sprawdzania wszystkiego',Q(g,'[data-a=scan]').count()==0);Q(g,'[data-a=unsum]').click();ok('  powrót do listy',Q(g,'form').count()==1 and 'Śmietanka' in tx(g) and g.evaluate('window.szukano||0')==n,tx(g)[:200])
  b.close()
finally:srv.terminate()
print('BAD',bad)
