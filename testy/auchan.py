# Koszyk Auchan: przekazanie listy z Planera i skrypt na atrapie sklepu (testy/sklep.html). Prawdziwego sklepu nie dotyka.
import os,json,base64,subprocess,time
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8141','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
bad=0;JS=open(R+'/auchan/planer-auchan.user.js').read();SK=open(T+'/sklep.html').read()
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,x)
def kod(it,t='1'):return 'planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':t,'i':it}).encode()).decode().rstrip('=')
IT=[['p_banan','Banany',6,'szt.',6,'6 szt.',1],['p_jajka','Jajka',14,'szt.',2,'2 × opak. 10 szt.',10],['p_mleko_kokos','Mleczko kokosowe',800,'ml',2,'2 × puszka 400 ml',400],['p_jogurt_kozi','Jogurt kozi',700,'g',2,'2 × kubek 400 g',400],['p_czosnek','Czosnek',10,'ząbków',1,'1 × główka',10],['x_1','Świeczki <b>x</b>',0,'',1,'']]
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
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod(IT));g.wait_for_timeout(300);ok('lista odebrana, adres czysty','0 z 6' in tx(g) and '#' not in g.url,g.url);g.screenshot(path=O+'/au1.png')
  Q(g,'[data-a=auto]').click();Q(g,'form').wait_for(timeout=40000);g.wait_for_timeout(1500);k=kos(g)
  ok('automat: pewne trafienia',k=={'00034041':1,'00706845':2,'00670209':2},k);ok('bez BIO, ściółkowych i reklam',not set(k)&{'00262893','00111111','00635271'})
  ok('niepewne zostały do wyboru','3 z 6' in tx(g) and 'Jogurt kozi' in tx(g),tx(g)[:90]);g.screenshot(path=O+'/au2.png')
  ok('niedostępny pominięty na liście wyników',Q(g,'[data-i="00777777"]').count()==0)
  Q(g,'[data-a=more][data-i="00777778"]').click();ok('ilość +1',Q(g,'.r i').first.inner_text()=='3',Q(g,'.r i').first.inner_text());Q(g,'[data-a=less][data-i="00777778"]').click();Q(g,'[data-a=pick][data-i="00777778"]').click();g.wait_for_timeout(7500)
  ok('przetworzony czosnek nie idzie sam','Czosnek' in tx(g) and not kos(g).get('00888888'));Q(g,'[data-a=skip]').click();g.wait_for_timeout(6500);ok('wybór ręczny w koszyku',kos(g).get('00777778')==2,kos(g));ok('pusty wynik i brak wstrzyknięcia HTML','Brak dostępnych' in tx(g) and 'Świeczki <b>x</b>' in tx(g),tx(g)[:120])
  Q(g,'[data-a=skip]').click();g.wait_for_timeout(200);ok('podsumowanie','Gotowe' in tx(g) and 'Bakoma' in tx(g) and Q(g,'a[href="/basket"]').count()==1);g.screenshot(path=O+'/au3.png');ok('nie klika niczego poza dodawaniem',all(x.startswith(('Dodaj','Zwiększ')) for x in g.evaluate('klik')))
  # druga lista: pamięta wybory; w koszyku już coś jest, więc nie dubluje
  g.evaluate("h=>{location.hash=h}",kod(IT[:4],'2'));g.wait_for_timeout(400);ok('nowa lista od zera','0 z 4' in tx(g));Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan >> text=Gotowe',timeout=40000);ok('zapamiętany jogurt, nic nie zdublowane',kos(g)=={'00034041':1,'00706845':2,'00670209':2,'00777778':2},kos(g))
  g.reload();g.wait_for_timeout(400);Q(g,'.f').click();ok('postęp przetrwał przeładowanie','4 z 4' in tx(g));g.evaluate("h=>{location.hash=h}",kod(IT[:4],'2'));g.wait_for_timeout(300);ok('ta sama lista nie kasuje postępu','4 z 4' in tx(g))
  # brak logowania
  g=sklep({'login':1});g.goto('https://zakupy.auchan.pl/#'+kod(IT[:2]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan .e',timeout=20000);ok('prosi o logowanie','Zaloguj' in tx(g) and '0 z 2' in tx(g),tx(g)[:160])
  # captcha w trakcie: zatrzymuje się i niczego nie próbuje
  g=sklep({'captcha':2});g.goto('https://zakupy.auchan.pl/#'+kod(IT[:3]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan .e',timeout=30000);ok('captcha: stop i prośba do człowieka','potwierdzenie' in tx(g) and '1 z 3' in tx(g),tx(g)[:160]);g.screenshot(path=O+'/au4.png')
  # sklep nie pozwala na więcej sztuk
  g=sklep({'max':1});g.goto('https://zakupy.auchan.pl/#'+kod([IT[2]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan >> text=Gotowe',timeout=30000);ok('mniej niż na liście jest zaznaczone','mniej niż na liście' in tx(g))
  # zatrzymanie i jasny motyw
  g=sklep({'slow':900},'light');g.goto('https://zakupy.auchan.pl/#'+kod(IT));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_timeout(500);Q(g,'[data-a=stop]').click();g.wait_for_timeout(4500);n1=kos(g);g.wait_for_timeout(3500);ok('stop zatrzymuje',kos(g)==n1 and Q(g,'form').count()==1,n1);g.screenshot(path=O+'/au5.png')
  # stop w trakcie dokładania sztuk
  g=sklep({'slow':500});g.goto('https://zakupy.auchan.pl/#'+kod([['p_mleko_kokos','Mleczko kokosowe',3200,'ml',8,'8 × puszka 400 ml',400]]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_function("JSON.parse(sessionStorage.b||'{}')['00670209']>=2",timeout=20000);Q(g,'[data-a=stop]').click();g.wait_for_timeout(1500);n1=kos(g)['00670209'];g.wait_for_timeout(4000);ok('stop przerywa dokładanie',kos(g)['00670209']==n1<8,kos(g));ok('  panel zna stan koszyka',f'w koszyku: {n1}' in tx(g),tx(g)[-160:])
  # towar luzem liczony w sztukach: pierwszy raz wybiera człowiek, potem automat pamięta przelicznik
  CE=lambda n:[['p_cebula','Cebula',n,'szt.',n,f'{n} szt.',1]]
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod(CE(6)));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();Q(g,'form').wait_for(timeout=20000);g.wait_for_timeout(900);ok('luz nie idzie automatem ani po 6 sztuk',kos(g)=={} and Q(g,'.r i').first.inner_text()=='1',(kos(g),Q(g,'.r i').first.inner_text()));Q(g,'[data-a=more]').first.click();Q(g,'[data-a=pick]').first.click();g.wait_for_timeout(2500);g.evaluate("sessionStorage.b='{}'");g.evaluate("h=>{location.hash=h}",kod(CE(3),'9'));g.wait_for_timeout(300);g.reload();g.wait_for_timeout(300);Q(g,'.f').click() if Q(g,'.f').count() else None;Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan >> text=Gotowe',timeout=20000);ok('pamięta przelicznik (6 szt. = 2, więc 3 szt. = 1)',kos(g)=={'00555555':1},kos(g))
  # dwie pozycje listy, ten sam produkt
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod([['p_a','Mleczko kokosowe',400,'ml',1,'',400],['x_b','Mleczko kokosowe',0,'',1,'']]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan >> text=Gotowe',timeout=20000);ok('ten sam produkt dwa razy sumuje się',kos(g)=={'00670209':2},kos(g))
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
