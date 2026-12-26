# Kosz w podsumowaniu Auchan: usuwa produkt z koszyka sklepu bez szukania go tam, nic innego nie rusza, a nietrafionego nie dobiera drugi raz.
import os,json,base64,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
bad=0;J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;SK=open(T+'/sklep.html').read()
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
def kod(it,t='1'):return 'planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':t,'w':'2026-12-25|2026-12-25T10:00','i':it}).encode()).decode().rstrip('=')
MK=['p_mleczko_kok','Mleczko kokosowe',800,'ml',2,'2 × puszka 400 ml',400,'sucho'];SM=['p_sm','Śmietanka 30%',250,'ml',1,'1 × 250 ml',250,'nab'];CE=['p_cebula','Cebula',2,'szt.',2,'2 szt.',1,'warz'];MK2=['p_mk2','Mleczko kokosowe',400,'ml',1,'1 × puszka 400 ml',400,'sucho']
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def sklep(ss={},w=393,h=852,tryb='light'):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,color_scheme=tryb,service_workers='block');c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));c.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl')
    c.add_init_script('if(!sessionStorage.on){sessionStorage.on=1;'+''.join('sessionStorage[%s]=%s;'%(json.dumps(k),json.dumps(v)) for k,v in ss.items())+'}document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})');g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:'sessionStorage' in str(e) or ok('błąd strony',False,str(e)));return g
  Q=lambda g,s:g.locator('#planer-auchan '+s);kos=lambda g:json.loads(g.evaluate("sessionStorage.b||'{}'"));tx=lambda g:Q(g,'.p').inner_text();res=lambda g:json.loads(g.evaluate("localStorage['planer.lista']"))['res'];nie=lambda g:json.loads(g.evaluate("localStorage['planer.nie']||'{}'"))
  got=lambda g,t=90000:(g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=t),g.wait_for_timeout(250))
  def start(lista,ss={},**k):
    g=sklep(ss,**k);g.goto('https://zakupy.auchan.pl/#'+kod(lista));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);return g
  def otworz(g):g.evaluate("document.getElementById('planer-auchan').shadowRoot.querySelectorAll('details').forEach(d=>d.open=true)")
  def kosz(g,n):otworz(g);Q(g,'li:has-text("%s") [data-a=del]'%n).first.click();g.wait_for_function("(()=>{const e=document.getElementById('planer-auchan').shadowRoot.querySelector('.e');return e&&!/Usuwam/.test(document.getElementById('planer-auchan').shadowRoot.textContent)})()",timeout=60000)
  def wynik(g):
    Q(g,'[data-a=give]').click();g.wait_for_timeout(300);t=g.evaluate('navigator.clipboard.readText()').split('=')[1];return {x[0]:x for x in json.loads(base64.urlsafe_b64decode(t+'==='))['r']}
  # zwykłe usunięcie pewnego trafienia
  g=start([MK,SM,CE]);k0=kos(g);kosz(g,'Śmietanka 30%');x=tx(g);ok('usuwa tylko ten produkt',k0=={'00670209':2,'00606871':1,'00297778':1} and kos(g)=={'00670209':2,'00297778':1},(k0,kos(g)));ok('  mówi, co zrobił, i licznik spada','Usunięte z koszyka: Śmietanka UHT 30%' in x and 'Dodane: 2 z 3' in x and 'usunięte z koszyka: Śmietanka' in x,x[:500])
  w=wynik(g);ok('  do Planera idzie jako brak, reszta w koszyku',w['p_sm'][1]=='b' and w['p_mleczko_kok'][1]=='k',w);ok('  pewne trafienie nie trafia na listę niechcianych',nie(g)=={},nie(g));Q(g,'[data-a=rep]').click();g.wait_for_timeout(300);y=g.evaluate('navigator.clipboard.readText()');ok('  widać w raporcie','USUNIĘTE: Śmietanka UHT 30%' in y,y)
  otworz(g);Q(g,'li:has-text("Śmietanka 30%") [data-a=swap]').click();Q(g,'[data-a=pick][data-i="00606871"]').wait_for(timeout=20000);Q(g,'[data-a=pick][data-i="00606871"]').click();got(g);ok('  można wybrać z powrotem',kos(g).get('00606871')==1 and 'Dodane: 3 z 3' in tx(g),(kos(g),tx(g)[:200]))
  # ten sam produkt dla dwóch pozycji: druga zostaje w całości
  g=start([MK,MK2]);k0=kos(g);otworz(g);Q(g,'[data-a=del]').first.click();g.wait_for_selector('#planer-auchan >> text=dla innej pozycji',timeout=30000);r=[k for k,v in res(g).items() if v.get('us')];ok('wspólny produkt: znika tylko część tej pozycji',k0=={'00670209':3} and len(r)==1 and kos(g)=={'00670209':1 if r==['p_mleczko_kok'] else 2},(k0,kos(g),r))
  # w koszyku było więcej, niż trzeba na listę: nadwyżka zostaje i jest o tym mowa
  g=start([SM],{'b':'{"00606871":3}'});kosz(g,'Śmietanka 30%');ok('wcześniejsza nadwyżka zostaje, z wyjaśnieniem',kos(g)=={'00606871':2} and 'Zostało 2 szt.' in tx(g),(kos(g),tx(g)[:300]))
  # wątpliwe trafienie: po usunięciu automat nie bierze go ponownie, także przy nowej liście
  KD=['p_krew','Krem pistacjowy',0,'szt.',1,'1 × słoik',1,'sniad'];g=start([KD,CE]);i=res(g)['p_krew']['id'];g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.res.p_krew.spr='sprawdź rodzaj';localStorage['planer.lista']=JSON.stringify(l)}");g.reload();g.wait_for_timeout(400);Q(g,'[data-a=open]').click();kosz(g,'Krem pistacjowy');ok('nietrafiony zapamiętany',nie(g)=={'p_krew':[i]} and i not in kos(g),(nie(g),kos(g)))
  g.goto('about:blank');g.goto('https://zakupy.auchan.pl/#'+kod([KD],'2'));g.wait_for_timeout(400);Q(g,'[data-a=auto]').click();got(g);ok('  następnym razem automat go omija',i not in kos(g),(kos(g),tx(g)[:300]))
  otworz(g);Q(g,'li:has-text("Krem pistacjowy") [data-a=swap]').click();Q(g,'[data-a=pick][data-i="%s"]'%i).wait_for(timeout=20000);Q(g,'[data-a=pick][data-i="%s"]'%i).click();got(g);ok('  ręczny wybór go przywraca',kos(g).get(i)==1 and nie(g)=={'p_krew':[]},(kos(g),nie(g)))
  # „Dalej automatem” po usunięciu nie dodaje go z powrotem
  g=start([MK,SM]);kosz(g,'Śmietanka 30%');g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.i.push({k:'p_cebula',n:'Cebula',need:2,u:'szt.',p:2,l:'2 szt.',pk:1,c:'warz'});l.at=2;localStorage['planer.lista']=JSON.stringify(l)}");g.reload();g.wait_for_timeout(400);Q(g,'[data-a=open]').click();Q(g,'[data-a=auto]').first.click();got(g);ok('dalszy automat nie przywraca usuniętego',kos(g)=={'00670209':2,'00297778':1},kos(g))
  # ktoś usunął już ręcznie w koszyku: nic nie dodaje i nie psuje
  g=start([MK,SM]);g.evaluate("sessionStorage.b='{\"00670209\":2}'");g.reload();g.wait_for_timeout(400);Q(g,'[data-a=open]').click();kosz(g,'Śmietanka 30%');ok('usunięty wcześniej ręcznie: tylko porządek na liście',kos(g)=={'00670209':2} and 'Dodane: 1 z 2' in tx(g),(kos(g),tx(g)[:300]))
  # sklep nie reaguje: nie udaje, że usunął
  g=start([MK,SM]);g.evaluate("sessionStorage.gluchy='00606871'");kosz(g,'Śmietanka 30%');ok('brak potwierdzenia: uczciwy komunikat, pozycja zostaje','nie potwierdził usunięcia' in tx(g) and 'Dodane: 2 z 2' in tx(g) and kos(g).get('00606871')==1,tx(g)[:300]);g.evaluate("sessionStorage.removeItem('gluchy')");kosz(g,'Śmietanka 30%');ok('  druga próba działa','00606871' not in kos(g),kos(g))
  # produktu nie ma w wynikach
  g=start([SM,MK]);g.evaluate("sessionStorage.pusto='smietanka';sessionStorage.pustych=9");kosz(g,'Śmietanka 30%');ok('brak w wynikach: mówi, gdzie usunąć','Nie widzę tego produktu' in tx(g) and kos(g).get('00606871')==1,tx(g)[:300])
  # przeładowanie strony w trakcie: kończy raz i otwiera podsumowanie
  g=start([SM,MK]);g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.dl={k:'p_sm',at:Date.now(),x:0};localStorage['planer.lista']=JSON.stringify(l)}");g.goto('https://zakupy.auchan.pl/search?q=x');g.wait_for_selector('#planer-auchan >> text=Usunięte z koszyka',timeout=30000);ok('po przeładowaniu dokańcza usuwanie',kos(g)=={'00670209':2},kos(g))
  g=start([SM,MK]);g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.dl={k:'p_sm',at:Date.now()-9e5,x:0};localStorage['planer.lista']=JSON.stringify(l)}");g.reload();g.wait_for_timeout(2500);ok('  stare, przerwane usuwanie nie rusza samo',kos(g).get('00606871')==1 and Q(g,'.f').count()==1,kos(g))
  # blokada 403 w trakcie: koniec, bez ponowień
  g=start([SM,MK]);g.evaluate("sessionStorage.blok403=1");kosz(g,'Śmietanka 30%');ok('blokada: staje i pamięta postęp','wstrzymał' in tx(g) and kos(g).get('00606871')==1 and res(g)['p_sm']['s']=='ok',tx(g)[:200])
  # w trakcie usuwania inne przyciski śpią
  g=start([SM,MK],{'slow':'900'});otworz(g);Q(g,'li:has-text("Śmietanka 30%") [data-a=del]').click();g.wait_for_timeout(120);z=Q(g,'[data-a=swap]:not([disabled])').count();u='Usuwam z koszyka' in tx(g);g.wait_for_selector('#planer-auchan >> text=Usunięte z koszyka',timeout=30000);ok('w trakcie: opis i zablokowane przyciski',z==0 and u,(z,u))
  # rozwinięta sekcja nie zwija się po usunięciu
  g=start([SM,MK]);Q(g,'summary:has-text("Pewne")').click();Q(g,'li:has-text("Śmietanka 30%") [data-a=del]').click();g.wait_for_selector('#planer-auchan >> text=Usunięte z koszyka',timeout=30000);ok('rozwinięta sekcja zostaje rozwinięta',Q(g,'li:has-text("Mleczko kokosowe")').first.is_visible())
  # sklep nie pokazuje świeżych: wyjaśnienie i ponowne szukanie samych braków
  SW=[['p_%s'%k,n,2,'szt.',2,'2 szt.',1,'warz'] for k,n in(('cebula','Cebula'),('marchew','Marchewka'),('banan','Banany'))]+[['p_filet','Filet z kurczaka',900,'g',2,'2 × tacka ok. 500 g',500,'mieso']]
  g=start(SW+[MK]);ok('gdy świeże są, nie ma wyjaśnienia ani ponawiania','świeżych' not in tx(g) and 'jeszcze raz' not in tx(g),tx(g)[:300]);k1=kos(g)
  g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);for(const k of ['p_cebula','p_marchew','p_banan','p_filet'])l.res[k]={s:'brak',c:11,al:[]};localStorage['planer.lista']=JSON.stringify(l);sessionStorage.b='{\"00670209\":2}'}");g.reload();g.wait_for_timeout(400);Q(g,'[data-a=open]').click();x=tx(g);ok('wyjaśnia brak świeżych','wielu świeżych produktów (4)' in x and 'brakujących jeszcze raz (4)' in x,x[:700]);g.screenshot(path=O+'/usun_swieze.png')
  n=g.evaluate("window.szukano||0");Q(g,'[data-a=auto]').click();got(g);ok('  ponowne szukanie dodaje tylko brakujące',kos(g)==k1 and 'świeżych' not in tx(g),(kos(g),k1))
  # to, co leżało w koszyku wcześniej, zostaje (znalezione przez recenzenta)
  SM3=['p_sm','Śmietanka 30%',750,'ml',3,'3 × 250 ml',250,'nab'];ID='00606871'
  g=start([SM3],{'b':'{"00794095":1}'});r=res(g)['p_sm'];k0=kos(g);kosz(g,'Śmietanka 30%');ok('automat dołożył do Twojej sztuki: Twoja zostaje',r['id']=='00794095' and k0=={'00794095':2} and kos(g)=={'00794095':1} and 'Zostało 1' in tx(g),(r,k0,kos(g)))
  g=sklep({'b':'{"%s":2}'%ID,'max':'3'});g.goto('https://zakupy.auchan.pl/#'+kod([SM]));g.wait_for_timeout(300);Q(g,'[data-a=hand]').click();s='[data-i="%s"]'%ID;Q(g,'[data-a=pick]'+s).wait_for(timeout=20000)
  for _ in range(2):Q(g,'[data-a=more]'+s).click()
  Q(g,'[data-a=pick]'+s).click();got(g);k0=kos(g);kosz(g,'Śmietanka 30%');ok('sklep przyjął mniej, niż chciałem: Twoje dwie zostają',k0=={ID:3} and kos(g)=={ID:2},(k0,kos(g)))
  g=start([SM],{'b':'{"%s":3}'%ID});g.evaluate("sessionStorage.spozni='%s'"%ID);kosz(g,'Śmietanka 30%');a1='nie potwierdził' in tx(g);g.wait_for_timeout(3500);k1=kos(g);kosz(g,'Śmietanka 30%');ok('spóźnione potwierdzenie i druga próba: nie schodzi niżej',a1 and k1=={ID:2} and kos(g)=={ID:2} and 'Usunięte' in tx(g),(a1,k1,kos(g)))
  g=start([SM3],{'b':'{"%s":5}'%ID,'slow':'700'});k0=kos(g)[ID];otworz(g);Q(g,'li:has-text("Śmietanka 30%") [data-a=del]').click();g.wait_for_function("JSON.parse(sessionStorage.b)['%s']<=%d-1"%(ID,k0),timeout=30000,polling=20);k1=kos(g)[ID];g.reload();g.wait_for_selector('#planer-auchan >> text=Usunięte z koszyka',timeout=60000);d=res(g)['p_sm'];ok('przeładowanie w połowie: kończy na właściwej ilości',k0==5 and k1>2 and kos(g)=={ID:2} and d.get('us'),(k0,k1,kos(g),d))
  g=start([SM],{'b':'{"%s":3}'%ID});g.evaluate("sessionStorage.gluchy='%s'"%ID);kosz(g,'Śmietanka 30%');g.evaluate("sessionStorage.removeItem('gluchy');sessionStorage.b='{\"%s\":6}'"%ID);g.reload();g.wait_for_timeout(400);Q(g,'[data-a=open]').click();kosz(g,'Śmietanka 30%');ok('po nieudanej próbie ktoś dołożył sztuki: one zostają',kos(g)=={ID:5},kos(g))
  g=start([SM3],{'b':'{"00794095":1}'});g.evaluate("sessionStorage.gluchy='00794095'");kosz(g,'Śmietanka 30%');w=wynik(g)['p_sm'];ok('nieudane usunięcie nie zmienia ilości dla Planera',w[1]=='k' and w[4]==2,w)
  g=start([SM3],{'b':'{"00794095":1}'});otworz(g);Q(g,'li:has-text("Śmietanka 30%") [data-a=swap]').click();Q(g,'[data-a=pick][data-i="00794095"]').wait_for(timeout=20000);Q(g,'[data-a=pick][data-i="00794095"]').click();got(g);k0=kos(g);kosz(g,'Śmietanka 30%');ok('zamiana na ten sam produkt nie dokłada, a kosz nadal zostawia Twoją sztukę',k0=={'00794095':2} and kos(g)=={'00794095':1},(k0,kos(g)))
  # wspólny produkt i za mało sztuk w sklepie: zamiana na to samo nie zabiera drugiej pozycji
  for mniej in(0,1):
    g=start([MK,['p_mk3','Mleczko kokosowe',1200,'ml',3,'3 × puszka 400 ml',400,'sucho']],{'max':'3'});r0=res(g);x='p_mk3' if r0['p_mk3']['s']=='mniej' else 'p_mleczko_kok';y='p_mleczko_kok' if x=='p_mk3' else 'p_mk3';i=[z['k'] for z in json.loads(g.evaluate("localStorage['planer.lista']"))['i']].index(x);otworz(g);Q(g,'[data-a=swap][data-i="%d"]'%i).click();Q(g,'[data-a=pick][data-i="00670209"]').wait_for(timeout=20000)
    for _ in range(9 if mniej else 0):Q(g,'[data-a=less][data-i="00670209"]').click()
    Q(g,'[data-a=pick][data-i="00670209"]').click();g.wait_for_timeout(1500);got(g);r=res(g);ok('wspólny produkt, za mało w sklepie: '+('mniejsza ilość nie rusza drugiej pozycji' if mniej else 'nadal „mniej”'),r0[x]['s']=='mniej' and kos(g)=={'00670209':3} and r[y]['g']==r0[y]['g'] and (mniej or r[x]['s']=='mniej'),(r0,kos(g),r))
  # usuwanie na stronie koszyka, gdzie karta znika
  g=start([SM,CE]);g.goto('https://zakupy.auchan.pl/basket');g.wait_for_timeout(600);Q(g,'[data-a=open]').click();kosz(g,'Śmietanka 30%');ok('na stronie koszyka: rozpoznaje, że zniknął',kos(g)=={'00297778':1} and 'Usunięte' in tx(g) and wynik(g)['p_sm'][1]=='b' and wynik(g)['p_sm'][3]=='usunięte',(kos(g),tx(g)[:300]))
  # ponowne szukanie braków przerwane przeładowaniem: kończy samo i nie kręci się w kółko
  g=start([CE,MK]);g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.res.p_cebula={s:'brak',c:11,al:[]};l.res.p_mleczko_kok={s:'brak',c:9,al:[]};l.rt={p_cebula:1,p_mleczko_kok:2};l.go=Date.now();localStorage['planer.lista']=JSON.stringify(l);sessionStorage.b='{}'}");g.reload();got(g,40000);l=json.loads(g.evaluate("localStorage['planer.lista']"));ok('ponowne szukanie rusza dalej po przeładowaniu, najwyżej dwa razy na pozycję',kos(g)=={'00297778':1} and 'rt' not in l and 'go' not in l,(kos(g),l.get('rt'),l.get('go')))
  # rzecz spoza listy, która leży w koszyku
  g=start([SM,CE],{'b':'{"00670209":3}'});otworz(g);ok('rzeczy spoza listy są w podsumowaniu','nie na liście (1)' in tx(g) and Q(g,'[data-a=del][data-i="x00670209"]').count()==1,tx(g)[-400:]);g.screenshot(path=O+'/usun_spoza.png');Q(g,'[data-a=del][data-i="x00670209"]').click();g.wait_for_selector('#planer-auchan >> text=Usunięte z koszyka',timeout=30000);ok('  kosz usuwa całość i nic poza tym',kos(g)=={'00606871':1,'00297778':1} and 'nie na liście' not in tx(g) and 'Dodane: 2 z 2' in tx(g),(kos(g),tx(g)[:300]))
  g=start([SM,CE],{'b':'{"00670209":3}'});g.evaluate("sessionStorage.gluchy='00670209'");otworz(g);Q(g,'[data-a=del][data-i="x00670209"]').click();g.wait_for_selector('#planer-auchan >> text=nie potwierdził usunięcia',timeout=30000);ok('  brak potwierdzenia: zostaje na liście rzeczy',kos(g)['00670209']==3 and 'nie na liście (1)' in tx(g),kos(g))
  g.evaluate("()=>{sessionStorage.removeItem('gluchy');const l=JSON.parse(localStorage['planer.lista']);l.dl={k:'x00670209',at:Date.now(),x:0};localStorage['planer.lista']=JSON.stringify(l)}");g.goto('https://zakupy.auchan.pl/search?q=x');g.wait_for_selector('#planer-auchan >> text=Usunięte z koszyka',timeout=30000);ok('  po przeładowaniu dokańcza',kos(g)=={'00606871':1,'00297778':1},kos(g))
  # wygląd: mieści się na wąskim telefonie
  for w,h,t in((393,852,'light'),(320,568,'dark')):
    g=start([['p_marchew','Marchewka',14,'szt.',14,'14 szt. · potrzeba',1,'warz'],SM,CE],w=w,h=h,tryb=t);otworz(g);g.wait_for_timeout(200);z=g.evaluate("[...document.getElementById('planer-auchan').shadowRoot.querySelectorAll('li')].map(l=>{const d=l.querySelector('div').getBoundingClientRect(),q=[...l.querySelectorAll('button')].map(b=>b.getBoundingClientRect());return [d.width,Math.min(...q.map(b=>Math.min(b.width,b.height))),Math.max(...q.map(b=>b.right)),q.every((b,i)=>!i||b.left>=q[i-1].right)]})");ok('%d px: tekst ma miejsce, przyciski 44 px'%w,all(a[0]>=(120 if w==320 else 180) and a[1]>=44 and a[2]<=w-8 and a[3] for a in z),z);g.screenshot(path=O+'/usun_%d.png'%w)
  b.close()
print('BAD',bad);sys.exit(1 if bad else 0)
