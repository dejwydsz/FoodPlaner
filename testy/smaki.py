# Jedna pozycja, kilka smaków: podział po równo na te, które sklep ma, jeden wynik w Planerze i pole w oknie produktu.
import os,json,subprocess,time,base64
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
import panel
srv=subprocess.Popen(['python3','-I','-m','http.server','8171','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;JS=panel.odkryj(JS)
SM=[('00629930','naturalny'),('00629947','truskawkowy'),('00629949','stracciatella'),('00994051','ciasteczkowy'),('00629944','waniliowy')]
def sk(orz=False,bez=()):
  l=[x for x in SM if x[1] not in bez]+([('00629999','orzechowy')] if orz else [])
  s=open(T+'/sklep.html').read();a='const P=[';assert a in s
  return s.replace(a,a+''.join("['%s','Serek homogenizowany %s Piątnica 150 g','3,38','22,53 zł/kg'],"%x for x in l),1)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1);U='http://127.0.0.1:8171/index.html'
N='Serek homogenizowany Piątnica';MX='stracciatella, ciasteczkowy, orzechowy';ML=['p_maslo','Masło',150,'g',1,'1 × kostka 200 g',200,'nab']
S6=['p_serki',N,6,'szt.',6,'6 × kubek',1,'nab',MX]
def kod(it,t='1',**k):return 'planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':t,'w':'2027-01-01|2027-01-01T10:00:00.000Z','i':it,**k}).encode()).decode().rstrip('=')
def dek(t,p):t=t[len(p):];return json.loads(base64.urlsafe_b64decode(t+'='*(-len(t)%4)))
ST,CI,OR='00629949','00994051','00629999'
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def sklep(body,ss={}):
    c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block')
    c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=body))
    c.add_init_script('if(!sessionStorage.on){sessionStorage.on=1;'+''.join(f"sessionStorage['{k}']='{v}';" for k,v in ss.items())+'}document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})')
    c.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl');g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));return g
  Q=lambda g,s:g.locator('#planer-auchan '+s);kos=lambda g:json.loads(g.evaluate("sessionStorage.b||'{}'"));tx=lambda g:Q(g,'.p').inner_text()
  def idz(g,it,**k):
    g.goto('https://zakupy.auchan.pl/#'+kod(it,**k));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000)
  lst=lambda g:json.loads(g.evaluate("localStorage['planer.lista']"))
  g=sklep(sk());idz(g,[ML,S6]);ok('nie ma orzechowego: 3 + 3',{k:v for k,v in kos(g).items() if k in(ST,CI,OR)}=={ST:3,CI:3} and len(kos(g))==3,kos(g));ok('  jedno wyszukiwanie na wszystkie smaki',g.evaluate('window.szukano')<=3,g.evaluate('window.szukano'));ok('  w podsumowaniu dwa wiersze, nic nie brakuje','Dodane: 3 z 3' in tx(g) and 'stracciatella' in tx(g) and 'ciasteczkowy' in tx(g),tx(g)[:400]);g.screenshot(path=O+'/smaki.png')
  ok('  jest przycisk z wynikiem',Q(g,'[data-a=give]').count()+Q(g,'[data-a=sum]').count()>0)
  g=sklep(sk(True));idz(g,[S6]);ok('są trzy: po 2',kos(g)=={ST:2,CI:2,OR:2},kos(g))
  g=sklep(sk(True));idz(g,[S6[:2]+[7,'szt.',7,'7 × kubek',1,'nab',MX]]);ok('7 na trzy: 3 + 2 + 2',kos(g)=={ST:3,CI:2,OR:2},kos(g))
  g=sklep(sk(True));idz(g,[S6[:2]+[2,'szt.',2,'2 szt.',1,'nab',MX]]);ok('2 na trzy: 1 + 1',kos(g)=={ST:1,CI:1},kos(g))
  g=sklep(sk(bez=('ciasteczkowy',)));idz(g,[S6]);ok('jest tylko jeden: wszystkie 6 z niego',kos(g)=={ST:6},kos(g))
  g=sklep(sk(bez=('ciasteczkowy','stracciatella')));idz(g,[ML,S6]);ok('nie ma żadnego: nic innego nie wkładam','00900001' in kos(g) and len(kos(g))==1 and 'Dodane: 1 z 2' in tx(g),(kos(g),tx(g)[:300]))
  g=sklep(sk(),{'b':'{"%s":3}'%ST});idz(g,[S6]);ok('3 już leżały w koszyku: dokładam tylko drugi smak',kos(g)=={ST:3,CI:3},kos(g))
  g=sklep(sk(),{'slow':400});g.goto('https://zakupy.auchan.pl/#'+kod([S6]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_function("JSON.parse(sessionStorage.b||'{}')['%s']>=1"%ST,timeout=20000);Q(g,'[data-a=stop]').click();g.wait_for_timeout(2500);g.reload();g.wait_for_timeout(1000);Q(g,'[data-a=open]').click();g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000);ok('stop, przeładowanie i dalej: bez dubli',kos(g)=={ST:3,CI:3},kos(g))
  # wybór zapamiętany przy smaku zostaje przy nim, gdy zmieni się kolejność
  g=sklep(sk(True));g.add_init_script("if(location.host==='zakupy.auchan.pl'&&!localStorage['planer.wybory'])localStorage['planer.wybory']=JSON.stringify({'p_serki~stracciatella':{id:'%s',n:'Serek homogenizowany stracciatella Piątnica 150 g'}})"%ST);idz(g,[S6[:8]+['ciasteczkowy, orzechowy']],t='7');ok('zapamiętany smak nie przechodzi na inny',kos(g)=={CI:3,OR:3},kos(g))
  # usunięty jeden smak: wraca reszta; smak, który zniknął: pozycja zostaje na liście
  wyn1=lambda g:(Q(g,'[data-a=give]').count() or Q(g,'[data-a=sum]').click(),Q(g,'[data-a=give]').click(),g.wait_for_timeout(500),[x for x in dek(g.evaluate('navigator.clipboard.readText()'),'planerwynik=')['r'] if x[0]=='p_serki'])[3]
  g=sklep(sk());idz(g,[ML,S6]);Q(g,'li:has-text("ciasteczkowy") [data-a=del]').first.click();g.wait_for_timeout(300);d=Q(g,'li:has-text("ciasteczkowy") [data-a=del]');g.wait_for_function("!JSON.parse(sessionStorage.b)['%s']"%CI,timeout=20000);g.wait_for_timeout(1500);r=wyn1(g);ok('usunięty jeden smak: wraca 3 szt. drugiego',len(r)==1 and r[0][1]=='k' and r[0][4]==3 and r[0][6]==[[ST,3]],r)
  g=sklep(sk());idz(g,[ML,S6]);g.evaluate("k=>{const l=JSON.parse(localStorage['planer.lista']);l.res['p_serki~ciasteczkowy']={s:'brak',c:5};localStorage['planer.lista']=JSON.stringify(l)}");g.reload();g.wait_for_timeout(1000);Q(g,'[data-a=open]').click();g.wait_for_timeout(300);r=wyn1(g);ok('smak zniknął po podziale: nie udaje kompletu',r==[],r)
  # wynik do Planera i z powrotem
  c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("if(!localStorage.t){localStorage.t=1;localStorage['planer.auchan']='1';localStorage['planer.auwer']='99.0.0'}")
  c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));h=c.new_page();h.set_default_timeout(6000);h.on('pageerror',lambda e:ok('błąd strony',False,str(e)));h.goto(U);h.wait_for_timeout(2300);X=lambda s:h.evaluate('c=>__x(c)',s)
  X("(sheetProduct(null,{n:%s}),1)"%json.dumps(N));h.wait_for_timeout(300);ok('pole smaków w oknie produktu',h.locator('#sp-mix').is_visible());ok('  nic nie wystaje',h.evaluate('document.documentElement.scrollWidth<=innerWidth'));h.fill('#sp-mix',MX)
  h.screenshot(path=O+'/smaki_pole.png');X("(document.querySelector('#sp-u').value='szt.',document.querySelector('#sp-pk').value='1',document.querySelector('#sp-pkl').value='kubek',document.querySelector('#sp-cyc').checked=true,document.querySelector('#sp-packs').value='6',document.querySelector('#sp-every').value='7',1)");h.click('[data-act=savep]');h.wait_for_timeout(600)
  i=X("compute().filter(i=>i.name===%s).map(i=>({k:i.key,l:auL(i),p:i.p}))"%json.dumps(N))[0];K=i['k'];ok('zapisane i na liście',X("S.products['%s'].mix"%i['p'])==MX and i['l'].startswith('6 × kubek'),i)
  w=dek(X('auCode()'),'planer=');po=[x for x in w['i'] if x[0]==K][0];ok('do sklepu jedzie jedna pozycja ze smakami',po[8]==MX and po[4]==6,po);ok('  zwykłe pozycje bez zmian',all(len(x)==8 for x in w['i'] if x[0]!=K))
  g=sklep(sk());g.goto('https://zakupy.auchan.pl/#'+kod([po,ML],w=w['w']));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000)
  Q(g,'[data-a=give]').count() or Q(g,'[data-a=sum]').click();Q(g,'[data-a=give]').click();g.wait_for_timeout(500);wyn=g.evaluate('navigator.clipboard.readText()')
  ok('skrypt oddaje wynik',wyn.startswith('planerwynik='),wyn[:80]);r=[x for x in dek(wyn,'planerwynik=')['r'] if x[0]==K];ok('  jeden wiersz z sumą i podziałem',len(r)==1 and r[0][1]=='k' and r[0][2]==i['l'] and r[0][3]=='stracciatella ×3, ciasteczkowy ×3' and r[0][4]==6 and r[0][6]==[[ST,3],[CI,3]],r)
  X("(auTake(auRead(%s)),render(true),1)"%json.dumps(wyn));h.wait_for_timeout(500);a=X("S.plan.au['%s']"%K);ok('Planer: cała szóstka w koszyku',a['s']=='k' and a['q']==6 and a['m']==[[ST,3],[CI,3]],a)
  w2=dek(X('auCode()'),'planer=');ok('następnym razem oba smaki są zajęte',[ST,3] in w2['b'] and [CI,3] in w2['b'] and len([x for x in w2['kb'] if x[0][0]==K])==2,(w2['b'],w2['kb']))
  # koszyk w sklepie ktoś opróżnił: pozycja wraca raz, nie dwa razy, i znów dzieli się na smaki
  g=sklep(sk());g.goto('https://zakupy.auchan.pl/#'+kod([ML],'2',kb=w2['kb'],b=w2['b']));g.wait_for_timeout(700);Q(g,'[data-a=odnowa]').click();g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000)
  ok('koszyk opróżniony: wraca raz i znów dzieli się na smaki',kos(g)=={'00900001':1,ST:3,CI:3},kos(g));ok('  Planer dowie się o właściwej pozycji',K in lst(g)['ko'] and not any('~' in x for x in lst(g)['ko']),lst(g)['ko'])
  # puste pole i jeden smak = zwykła pozycja
  X("(sheetProduct('%s'),1)"%i['p']);h.fill('#sp-mix','');h.click('[data-act=savep]');h.wait_for_timeout(400);ok('wyczyszczone pole: zwykła pozycja',all(len(x)==8 for x in dek(X('auCode()'),'planer=')['i']))
  g=sklep(sk());idz(g,[S6[:8]+['stracciatella']]);ok('jeden smak: bez dzielenia, jedna pozycja',len(lst(g)['i'])==1 and len(kos(g))==1 and list(kos(g).values())==[6],(kos(g),lst(g)['i']))
  X("(localStorage.removeItem('planer.auchan'),sheetProduct('%s'),1)"%i['p']);ok('kto nie używa Auchan, nie widzi pola',h.locator('#sp-mix').count()==0)
  b.close()
finally:srv.terminate()
print('BAD',bad);raise SystemExit(1 if bad else 0)
