# Koszyk Auchan: przekazanie listy z Planera i skrypt na atrapie sklepu (testy/sklep.html). Prawdziwego sklepu nie dotyka.
import os,json,base64,subprocess,time
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8141','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
bad=0;JS=open(R+'/auchan/planer-auchan.user.js').read();SK=open(T+'/sklep.html').read()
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
  g=sklep();g.goto('https://zakupy.auchan.pl/');g.wait_for_timeout(300);ok('bez listy tylko przycisk',Q(g,'.f').count()==1);Q(g,'.f').click();ok('zachęta do wklejenia','Wklej' in tx(g))
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod(IT));g.wait_for_timeout(300);ok('lista odebrana, adres czysty','0 z 12' in tx(g) and '#' not in g.url,g.url);g.screenshot(path=O+'/au1.png')
  got=lambda g,t=120000:g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=t)
  t0=time.time();Q(g,'[data-a=auto]').click();got(g);k=kos(g);print('   czas',round(time.time()-t0,1),'s na',len(IT));ok('automat: dobry produkt i ilość',k==OCZ,{x:(k.get(x),OCZ.get(x)) for x in set(k)|set(OCZ) if k.get(x)!=OCZ.get(x)})
  TX=tx(g);ok('podsumowanie','Dodane: 10 z 12' in TX and 'Zerknij (2)' in TX and 'Do wybrania (2)' in TX,TX[:400]);ok('  oszczędność podana','zł mniej niż pierwsze trafienia' in TX,TX[:200]);ok('  bez wstrzyknięcia HTML','Świeczki <b>x</b>' in TX);g.screenshot(path=O+'/au2.png')
  ok('nie klika niczego poza dodawaniem',all(x.startswith(('Dodaj','Zwiększ')) for x in g.evaluate('klik')))
  # zamiana jednym dotknięciem: nowy wchodzi, stary wychodzi
  Q(g,'summary').click();Q(g,'li:has-text("Śmietanka 30%") [data-a=swap]').click();Q(g,'form').wait_for();g.wait_for_timeout(3500);ok('zamiana: widać obecny','Teraz w koszyku' in tx(g),tx(g)[:300]);g.screenshot(path=O+'/au3.png');Q(g,'[data-a=pick][data-i="00522523"]').click();got(g);k=kos(g);ok('  stary znika, nowy jest','00606871' not in k and k.get('00522523')==1,k)
  Q(g,'li:has-text("Jogurt grecki zwykły") [data-a=swap]').click();Q(g,'form').wait_for();g.wait_for_timeout(3000);Q(g,'[data-a=back]').click();ok('  powrót bez zmian',kos(g)==k and 'Dodane: 10 z 12' in tx(g))
  Q(g,'li:has-text("Czosnek") [data-a=swap]').click();Q(g,'form').wait_for();g.wait_for_timeout(3000);Q(g,'[data-a=pick]').first.click();got(g);ok('  wybór z „Do wybrania”','Dodane: 11 z 12' in tx(g) and kos(g).get('00888888')==1 and 'Usuń w koszyku' not in tx(g),tx(g)[:200])
  # ta sama potrzeba drugi raz: pamięta wybory i nie dubluje
  k=kos(g);g.evaluate("h=>{location.hash=h}",kod(IT[:9],'2'));g.wait_for_timeout(400);ok('nowa lista od zera','0 z 9' in tx(g));Q(g,'[data-a=auto]').click();got(g);ok('drugi raz nic nie zdublowane, śmietanka według wyboru',kos(g)==k,kos(g))
  g.reload();g.wait_for_timeout(400);Q(g,'.f').click();ok('postęp przetrwał przeładowanie','Dodane: 9 z 9' in tx(g),tx(g)[:700]);g.evaluate("h=>{location.hash=h}",kod(IT[:9],'2'));g.wait_for_timeout(300);ok('ta sama lista nie kasuje postępu','Dodane: 9 z 9' in tx(g))
  # brak logowania
  g=sklep({'login':1});g.goto('https://zakupy.auchan.pl/#'+kod(IT[:2]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan .e',timeout=20000);ok('prosi o logowanie','Zaloguj' in tx(g) and '0 z 2' in tx(g),tx(g)[:160])
  # captcha w trakcie: zatrzymuje się i niczego nie próbuje
  g=sklep({'captcha':2});g.goto('https://zakupy.auchan.pl/#'+kod(IT[:3]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan .e',timeout=30000);ok('captcha: stop i prośba do człowieka','potwierdzenie' in tx(g) and '1 z 3' in tx(g),tx(g)[:160]);g.screenshot(path=O+'/au4.png')
  # sklep nie pozwala na więcej sztuk
  g=sklep({'max':1});g.goto('https://zakupy.auchan.pl/#'+kod([IT[2]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('mniej niż na liście jest zaznaczone','mniej niż na liście' in tx(g))
  # zatrzymanie i jasny motyw
  g=sklep({'slow':900},'light');g.goto('https://zakupy.auchan.pl/#'+kod(IT));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_timeout(500);Q(g,'[data-a=stop]').click();g.wait_for_timeout(8000);n1=kos(g);g.wait_for_timeout(3500);ok('stop zatrzymuje',kos(g)==n1 and Q(g,'form').count()==1,n1);g.screenshot(path=O+'/au5.png')
  # stop w trakcie dokładania sztuk
  g=sklep({'slow':500});g.goto('https://zakupy.auchan.pl/#'+kod([['p_mleczko_kok','Mleczko kokosowe',3200,'ml',8,'8 × puszka 400 ml',400]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_function("JSON.parse(sessionStorage.b||'{}')['00670209']>=2",timeout=20000);Q(g,'[data-a=stop]').click();g.wait_for_timeout(1500);n1=kos(g)['00670209'];g.wait_for_timeout(5000);ok('stop przerywa dokładanie',kos(g)['00670209']==n1<8,kos(g));ok('  panel zna stan koszyka',f'w koszyku: {n1}' in tx(g),tx(g)[-160:])
  # po zatrzymaniu panel proponuje tylko brakujące sztuki
  g=sklep({'slow':300});g.goto('https://zakupy.auchan.pl/#'+kod([['p_mleczko_kok','Mleczko kokosowe',3200,'ml',8,'8 × puszka 400 ml',400]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_function("JSON.parse(sessionStorage.b||'{}')['00670209']>=3",timeout=20000);Q(g,'[data-a=stop]').click();Q(g,'form').wait_for();g.wait_for_timeout(6000);n1=kos(g)['00670209'];Q(g,'[data-a=pick][data-i="00670209"]').click();got(g);ok('stop, potem Dodaj: razem dokładnie 8',kos(g)=={'00670209':8},(n1,kos(g)))
  # wybór ręczny: Mniej, Pomiń, brak wyników, niedostępny niewidoczny; w trakcie zamiany nie da się uciec w połowie
  g=sklep({'slow':300});g.goto('https://zakupy.auchan.pl/#'+kod([['p_jg','Jogurt grecki',800,'g',2,'2 × kubek',400],IT[11]]));g.wait_for_timeout(300);Q(g,'[data-a=hand]').click();Q(g,'[data-a=pick]').first.wait_for(timeout=15000);ok('niedostępnego nie ma na liście',Q(g,'[data-i="00777777"]').count()==0 and Q(g,'[data-a=pick][data-i="00777778"]').count()==1);i0=int(Q(g,'.r i').first.inner_text());Q(g,'[data-a=more]').first.click();Q(g,'[data-a=less]').first.click();Q(g,'[data-a=less]').first.click();ok('Więcej i Mniej',int(Q(g,'.r i').first.inner_text())==max(1,i0-1),i0);Q(g,'[data-a=skip]').click();g.wait_for_timeout(9000);ok('brak wyników opisany','Brak dostępnych' in tx(g),tx(g)[:150]);Q(g,'[data-a=skip]').click();got(g);ok('pominięte widać w podsumowaniu','pominięte' in tx(g) and 'Dodane: 0 z 2' in tx(g) and kos(g)=={})
  g=sklep({'slow':600});g.goto('https://zakupy.auchan.pl/#'+kod([IT[6]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);Q(g,'summary').click();Q(g,'[data-a=swap]').click();Q(g,'[data-a=pick][data-i="00522523"]').wait_for(timeout=15000);Q(g,'[data-a=pick][data-i="00522523"]').click();g.wait_for_timeout(100);ok('w trakcie zamiany powrót zablokowany',Q(g,'[data-a=back]').is_disabled());got(g);ok('  po zamianie tylko nowy',kos(g)=={'00522523':1},kos(g));ok('  klika tylko ilości',all(x.startswith(('Dodaj','Zwiększ','Zmniejsz')) for x in g.evaluate('klik')))
  # ręcznie ten sam produkt dla dwóch pozycji; mleko owsiane nie zamienia się w krowie po krótszym szukaniu
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_a','Mleczko kokosowe',800,'ml',2,'',400],['p_b','Mleczko kokosowe',800,'ml',2,'',400]]));g.wait_for_timeout(300);Q(g,'[data-a=hand]').click();Q(g,'[data-a=pick][data-i="00670209"]').wait_for(timeout=15000);Q(g,'[data-a=pick][data-i="00670209"]').click();g.wait_for_timeout(5000);Q(g,'[data-a=pick][data-i="00670209"]').click();got(g);ok('ręcznie dwa razy po 2 = 4',kos(g)=={'00670209':4},kos(g))
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_ms','Mleko sojowe',1000,'ml',1,'',1000]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('mleko sojowe: nie wkładam krowiego',kos(g)=={} and 'Do wybrania (1)' in tx(g),tx(g)[:200])
  # pełna nazwa nie daje wyników: „Zamień” ma pokazać to samo, co znalazł automat krótszą frazą
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_orzeszki','Orzeszki ziemne niesolone',200,'g',1,'1 × opak. 200 g',200,'sniad']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);k=kos(g);print('  ',k);Q(g,'summary').click() if Q(g,'summary').count() else None;Q(g,'[data-a=swap]').click();Q(g,'form').wait_for();g.wait_for_timeout(9500);ok('Zamień pokazuje podpowiedzi',Q(g,'[data-a=pick]').count()>=2,tx(g)[:200]);Q(g,'[data-a=pick][data-i="00444441"]').click();got(g);ok('  zamiana działa',kos(g)=={'00444441':1},kos(g))
  # sklep gubi kliknięcie (24.12: cytryny i ketchup na słabym zasięgu): druga próba na końcu, a gdy i ona zawiedzie, uczciwy opis
  TRZ=[IT[2],IT[6],IT[3]]
  g=sklep({'gubi':'00606871'});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('zgubione kliknięcie: dodane za drugim razem, bez dubla',kos(g)=={'00670209':2,'00606871':1,'00297778':1} and 'Dodane: 3 z 3' in tx(g),(kos(g),tx(g)[:200]))
  g=sklep({'gluchy':'00606871'});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('sklep nie potwierdza: opis i właściwy produkt w podpowiedzi','sklep nie potwierdził dodania' in tx(g) and 'Łaciata' in tx(g) and 'Dodane: 2 z 3' in tx(g),tx(g)[:300])
  # „Możesz taniej”: propozycje i zamiana jednym dotknięciem
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_feta','Feta',30,'g',1,'1 × kostka 200 g',200,'nab'],['p_filet','Filet z kurczaka',1100,'g',3,'3 × tacka ok. 500 g',500,'mieso'],['p_maslo','Masło',150,'g',1,'1 × kostka 200 g',200,'nab']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);k=kos(g);x=tx(g);ok('taniej: sekcja z kwotą','Możesz taniej (2) · do 30,60 zł' in x and 'Na zapas w dobrej cenie (1)' in x and k=={'00088692':1,'00371015':3,'00900001':1},(k,x[:600]));g.wait_for_timeout(200);g.screenshot(path=O+'/au_taniej.png')
  Q(g,'li:has-text("taniej o 12,11") [data-a=tan]').click();got(g);k=kos(g);ok('  feta zamieniona, stara usunięta',k=={'00082902':1,'00371015':3,'00900001':1} and 'Możesz taniej (1)' in tx(g),(k,tx(g)[:300]))
  Q(g,'li:has-text("taniej o 18,49") [data-a=tan]').click();got(g);k=kos(g);ok('  jedna tacka mniej',k.get('00371015')==2 and 'Możesz taniej' not in tx(g),(k,tx(g)[:300]))
  Q(g,'summary:has-text("Na zapas")').click();Q(g,'li:has-text("2+1") [data-a=tan]').click();got(g);k=kos(g);ok('  masło 2+1 zamiast jednego',k=={'00082902':1,'00371015':2,'00900002':3},k);W=json.loads(g.evaluate("localStorage['planer.wybory']||'{}'"));ok('  zapas i ilość nie zmieniają ulubionych, Favita tak','p_maslo' not in W and 'p_filet' not in W and W.get('p_feta',{}).get('id')=='00082902',W)
  # sklep potwierdza po 10 s: druga próba nie dubluje, a zamiana i tak usuwa stary produkt
  g=sklep({'spozni':'00606871'});g.goto('https://zakupy.auchan.pl/#'+kod(TRZ));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);k=kos(g);ok('spóźnione potwierdzenie: bez dubla',k=={'00670209':2,'00606871':1,'00297778':1},k)
  Q(g,'summary').click();Q(g,'li:has-text("Śmietanka 30%") [data-a=swap]').click();Q(g,'[data-a=pick][data-i="00522523"]').wait_for(timeout=15000);Q(g,'[data-a=pick][data-i="00522523"]').click();got(g);k=kos(g);ok('  zamiana po spóźnionym usuwa stary','00606871' not in k and k.get('00522523')==1,k)
  # zamiana po zmianie frazy: starego nie ma w nowych wynikach, a i tak ma zniknąć z koszyka (24.12: zostały dwie paczki orzeszków)
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([IT[6]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);Q(g,'summary').click();Q(g,'[data-a=swap]').click();Q(g,'[data-a=pick]').first.wait_for(timeout=15000);Q(g,'form input').fill('jogurt');Q(g,'form button').click();Q(g,'[data-a=pick][data-i="00777778"]').wait_for(timeout=15000);Q(g,'[data-a=pick][data-i="00777778"]').click();got(g);k=kos(g);ok('zamiana z inną frazą usuwa poprzedni','00606871' not in k and k.get('00777778') and 'Usuń w koszyku' not in tx(g),(k,tx(g)[:200]))
  # nieznana waga sztuki: człowiek poprawia raz, potem automat pamięta przelicznik
  RA=lambda n:[['p_ramb','Rambutan',n,'szt.',n,f'{n} szt.',1]]
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod(RA(6)));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('nieznana waga: 1 i prośba o zerknięcie',kos(g)=={'00666666':1} and 'sprawdź ilość' in tx(g),tx(g)[:200]);Q(g,'[data-a=swap]').click();Q(g,'form').wait_for();g.wait_for_timeout(2500);[Q(g,'[data-a=more]').first.click() for _ in range(2)];Q(g,'[data-a=pick]').first.click();got(g);ok('  poprawiona ilość',kos(g)=={'00666666':3},kos(g))
  g.evaluate("sessionStorage.b='{}'");g.evaluate("h=>{location.hash=h}",kod(RA(4),'9'));g.wait_for_timeout(300);g.reload();g.wait_for_timeout(300);Q(g,'.f').click() if Q(g,'.f').count() else None;Q(g,'[data-a=auto]').click();got(g);ok('  pamięta przelicznik (6 szt. = 3, więc 4 szt. = 2)',kos(g)=={'00666666':2},kos(g))
  # dwie pozycje listy, ten sam produkt
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_a','Mleczko kokosowe',400,'ml',1,'',400],['x_b','Mleczko kokosowe',0,'',1,'']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('ten sam produkt dwa razy sumuje się',kos(g)=={'00670209':2},kos(g))
  for h in('planer=zepsute','planer='):
    g=sklep();g.goto('https://zakupy.auchan.pl/#'+h);g.wait_for_timeout(250);ok('zły kod nie psuje strony',Q(g,'.f').count()==1)
  # strona Planera
  c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='dark',permissions=['clipboard-read','clipboard-write']);c.add_init_script(path=T+'/atrapa.js');c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK))
  g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8141/');g.wait_for_timeout(2300)
  ok('przycisk na liście domyślnie ukryty',g.locator('.auq').count()==0);g.click('.acct-fab');g.wait_for_timeout(500);g.screenshot(path=O+'/ust1.png');ok('zakładki, start na Planer',g.locator('#carry').is_visible() and not g.locator('#out').is_visible())
  for i,(z,e) in enumerate((('auchan','#auchan'),('konto','#out'),('dane','#exp'))):
    g.click(f'[data-tb={z}]');g.wait_for_timeout(150);ok('zakładka '+z,g.locator(e).is_visible());g.screenshot(path=O+f'/ust{i+2}.png')
  g.click('[data-tb=auchan]');g.click('#auchan');g.wait_for_timeout(900);g.screenshot(path=O+'/au6.png');g.check('#au-on');g.wait_for_timeout(200);do=g.locator('.cb[aria-pressed=false]').count()
  with c.expect_page() as pi:g.click('.auo')
  n=pi.value;n.wait_for_load_state();j=json.loads(base64.urlsafe_b64decode((n.url.split('#planer=')[1]+'===').encode()));print('  ',len(j['i']),j['i'][:3])
  ok('do sklepu idzie dokładnie to, co jeszcze do kupienia',len(j['i'])==do and do>0,(len(j['i']),do));ok('kod także w schowku',g.evaluate('navigator.clipboard.readText()')==n.url.split('#')[1])
  g.evaluate("document.querySelector('.aud').open=true");g.click('[data-act=aubm]');g.wait_for_timeout(200);z=g.evaluate('navigator.clipboard.readText()');ok('kod zakładki',z.startswith('javascript:') and '\n' not in z,len(z));g.click('[data-act=closebtn]');g.wait_for_timeout(300);ok('przycisk na liście',g.locator('.auq').is_visible());g.screenshot(path=O+'/au7.png')
  # zakładka naprawdę działa na stronie sklepu
  n.evaluate("u=>{location.href=u}",z);n.wait_for_timeout(500);ok('zakładka otwiera panel z listą',n.locator('#planer-auchan .p').count()==1 and f'0 z {do}' in n.locator('#planer-auchan .p').inner_text())
  b.close()
finally:srv.terminate()
print('BAD',bad)
