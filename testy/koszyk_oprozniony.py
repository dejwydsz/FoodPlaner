# Koszyk opróżniony w sklepie: rzeczy, które Planer miał za włożone, wracają do szukania. Pełny koszyk i niezalogowany niczego nie zmieniają.
import os,json,subprocess,time,base64,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8162','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0;ANON=False
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;import panel;JS=panel.odkryj(JS);SK=open(T+'/sklep.html').read();H=open(R+'/index.html').read();U='http://127.0.0.1:8162/index.html';RPC='**/rest/v1/rpc/przekaz_wyslij'
# ta sama umowa co funkcje w bazie (supabase/migrations)
class Serwer:
  def __init__(s):s.k={};s.log=[];s.dziala=True;s.ost={}
  def rpc(s,n,a):
    s.log.append(n)
    if n=='przekaz_otworz':s.k.setdefault(a['p_kod'],{'d':None,'w':0});return True
    if n=='przekaz_odbierz':
      x=s.k.get(a['p_kod'])
      if not x:return None
      if x['w']<=(a.get('p_mam') or 0):x['d']=None
      return {'wersja':x['w'],'dane':x['d']}
  def poloz(s,r):
    if r.request.method=='OPTIONS':r.fulfill(status=204,headers={'access-control-allow-origin':'*','access-control-allow-headers':'*'});return
    if not s.dziala:r.abort();return
    a=json.loads(r.request.post_data);x=s.k.get(a['p_kod']);s.log.append('wyslij')
    if x:x['d']=s.ost[a['p_kod']]=a['p_dane'];x['w']+=1
    r.fulfill(content_type='application/json',headers={'access-control-allow-origin':'*'},body='true' if x else 'false')
dek=lambda t:{x[0]:x for x in json.loads(base64.urlsafe_b64decode(t.split('=')[1]+'==='))['r']}
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def para(w=393,sch='light',uzywa=True):
    s=Serwer();c=b.new_context(viewport={'width':w,'height':852 if w>330 else 568},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme=sch);c.expose_function('__prz',s.rpc);c.add_init_script(path=T+'/atrapa.js')
    if uzywa:c.add_init_script("if(location.port==='8162'&&!localStorage.t){localStorage.t=1;localStorage['planer.auchan']='1';localStorage['planer.auwer']='99.0.0'}")
    c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H.replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)));c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK.replace('<main','<a href="/login">Zaloguj się</a><main') if ANON and r.request.url.split('#')[0].split('?')[0]=='https://zakupy.auchan.pl/' else SK));c.route(RPC,s.poloz)
    c.grant_permissions(['clipboard-read','clipboard-write'],origin='http://127.0.0.1:8162');c.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl');g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto(U);g.wait_for_timeout(2800);return s,c,g
  X=lambda g,s:g.evaluate('c=>__x(c)',s);IT=lambda g:X(g,"compute().map(i=>({k:i.key,n:i.name,s:i.status,au:i.au}))");Q=lambda g,s:g.locator('#planer-auchan '+s);tx=lambda g:Q(g,'.p').inner_text();KOD=lambda g:json.loads(g.evaluate("localStorage['planer.aukod']||'{}'"))
  wroc=lambda g:(g.evaluate("document.dispatchEvent(new Event('visibilitychange'))"),g.wait_for_timeout(1200))
  def arkusz(g):
    if not g.locator('#sheet [data-act=auget]').count():X(g,'sheetAuchan()');g.wait_for_timeout(300)
    g.click('#sheet [data-act=auget]')
  def sklep(c,h):
    g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:(g.url=='about:blank' and 'Access is denied for this document' in str(e)) or ok('błąd sklepu',False,str(e)));g.add_init_script('if(location.host==="zakupy.auchan.pl")document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})');g.goto('https://zakupy.auchan.pl/#'+h);g.wait_for_timeout(400);return g
  def krotka(g,ile=3):X(g,"(()=>{const st={};compute().filter(i=>i.status==='buy').slice(%d).forEach(i=>st[i.key]='got');plan({state:st})})()"%ile);g.wait_for_timeout(300)
  got=lambda g:g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000)
  UJ=lambda h:json.loads(base64.urlsafe_b64decode(h.split('=')[1]+'==='));lista=lambda g:X(g,"auWait(true),auCode(auUse())");kos=lambda a:json.loads(a.evaluate("sessionStorage.b||'{}'"));AU=lambda g:{i['n']:i['au'] for i in IT(g) if i['s']=='buy'};wys=lambda a:(a.wait_for_timeout(300),a.wait_for_selector('#planer-auchan >> text=Lista w Planerze uzupełni się sama',timeout=30000))
  NM=['Śmietanka 30%','Cebula','Mleko']
  def stan(g,wlozone):
    X(g,"(()=>{const st={},au={},w=%s;compute().forEach(i=>{st[i.key]=%s.includes(i.name)?'buy':'got'});plan({state:st});compute().filter(i=>i.status==='buy').forEach(i=>{if(w[i.name])au[i.key]={s:'k',l:auL(i),wk:startStr(),n:w[i.name][1],q:w[i.name][2],id:w[i.name][0]}});plan({au})})()"%(json.dumps(wlozone),json.dumps(NM)));g.wait_for_timeout(300)
  W={'Śmietanka 30%':['00522523','Śmietanka kremowa 30% Zott 200 g',1],'Cebula':['00297778','Cebula Warzywa Auchan 1 kg',1]}
  s,c,g=para();ok('pozycje do testu są w planie',all(n in [i['n'] for i in IT(g)] for n in NM),[i['n'] for i in IT(g)]);stan(g,W);h=lista(g);ok('lista niesie resztę i rezerwację w całości',[x[1] for x in UJ(h)['i']]==['Mleko'] and sorted(x[0][1] for x in UJ(h)['kb'])==['Cebula','Śmietanka 30%'],UJ(h))
  a=sklep(c,h);a.wait_for_timeout(700);x=tx(a);ok('na starcie mówi, co zrobi','Koszyk w Auchan jest pusty' in x and 'produkty: 2' in x and 'Zamówienie już złożone?' in x,x);a.screenshot(path=O+'/kop_1.png');Q(a,'[data-a=odnowa]').click();got(a);k=kos(a);ok('pusty koszyk: dodaje wszystko od nowa','Dodane: 3 z 3' in tx(a) and len(k)==3 and '00297778' in k,(tx(a)[:200],k));wys(a);wroc(g);ok('  Planer wie, co jest w koszyku naprawdę',AU(g)=={n:'k' for n in NM},AU(g));ok('  z nowym produktem, nie starym',X(g,"Object.values(S.plan.au).map(x=>x.id).includes('00522523')")==('00522523' in k),k)
  # ta sama lista otwarta drugi raz niczego nie dubluje
  k0=kos(a);a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+h);a.wait_for_timeout(500);ok('  ponowne otwarcie tej samej listy: komplet, bez dubli','Dodane: 3 z 3' in tx(a) and kos(a)==k0,tx(a)[:200]);c.close()
  # przerwane w połowie: nieszukane nie udają włożonych
  s,c,g=para();stan(g,W);a=sklep(c,lista(g));Q(a,'[data-a=odnowa]').click();a.wait_for_function("Object.keys(JSON.parse(localStorage['planer.lista']).res).length>=1",timeout=60000);Q(a,'[data-a=stop]').click();a.wait_for_timeout(5000);wroc(g);r=json.loads(a.evaluate("localStorage['planer.lista']"))['res'];z=AU(g);ok('przerwane: reszta wraca na listę',sum(v=='k' for v in z.values())==len(r)<3,(z,list(r)));c.close()
  # koszyk pełny: nic się nie zmienia
  s,c,g=para();stan(g,W);a=c.new_page();a.goto('https://zakupy.auchan.pl/');a.evaluate("localStorage.koszyk0=1");a.close();a=sklep(c,'x');a.evaluate("sessionStorage.b=JSON.stringify({'00522523':1,'00297778':1})");a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+lista(g));a.wait_for_timeout(500);ok('pełny koszyk: bez komunikatu o pustym','jest pusty' not in tx(a),tx(a));Q(a,'[data-a=auto]').click();got(a);k=kos(a);ok('  szuka tylko brakującego',k.pop('00522523')==1 and k.pop('00297778')==1 and len(k)==1 and 'Dodane: 1 z 1' in tx(a),(k,tx(a)[:200]));wys(a);wroc(g);ok('  Planer bez zmian',AU(g)=={n:'k' for n in NM},AU(g));c.close()
  # niezalogowany widzi zero, ale to nic nie znaczy
  ANON=True;s,c,g=para();stan(g,W);a=sklep(c,lista(g));a.wait_for_timeout(700);ok('niezalogowany: prosi o logowanie','Nie jesteś zalogowany' in tx(a),tx(a));Q(a,'[data-a=auto]').click();got(a);ok('  i nie dodaje drugi raz','Dodane: 1 z 1' in tx(a) and len(kos(a))==1,(tx(a)[:200],kos(a)));wys(a);wroc(g);ok('  Planer bez zmian',AU(g)=={n:'k' for n in NM},AU(g));c.close();ANON=False
  # licznik chwilowo pokazuje zero, a na stronie koszyka rzeczy są
  s,c,g=para();stan(g,W);a=sklep(c,lista(g));Q(a,'[data-a=odnowa]').wait_for();a.evaluate("sessionStorage.b=JSON.stringify({'00522523':1,'00297778':1})");Q(a,'[data-a=odnowa]').click();got(a);k=kos(a);ok('fałszywe zero: strona koszyka rozstrzyga',k.get('00522523')==1 and k.get('00297778')==1 and len(k)==3 and 'Dodane: 1 z 1' in tx(a),(k,tx(a)[:200]));c.close()
  # nic pewnego: licznik zero, ale strona koszyka nie mówi, że pusty
  s,c,g=para();stan(g,W);a=sklep(c,lista(g));a.evaluate("sessionStorage.bezNapisu=1");Q(a,'[data-a=odnowa]').click();got(a);ok('bez wyraźnego „koszyk jest pusty” nic nie oddaje','Dodane: 1 z 1' in tx(a),tx(a)[:200]);wys(a);wroc(g);ok('  Planer bez zmian',AU(g)=={n:'k' for n in NM},AU(g));c.close()
  # ta sama lista otwarta drugi raz tego samego dnia, a koszyk w międzyczasie opróżniony (także gdy reszta była już zrobiona)
  for zrob in(0,1):
    s,c,g=para();stan(g,W);h=lista(g);a=sklep(c,h);a.evaluate("sessionStorage.b=JSON.stringify({'00522523':1,'00297778':1})");a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+h);a.wait_for_timeout(400)
    if zrob:Q(a,'[data-a=auto]').click();got(a)
    else:a.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.bk=1;localStorage['planer.lista']=JSON.stringify(l)}")
    a.evaluate("sessionStorage.b='{}'");a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+h);a.wait_for_timeout(900);ok('druga wizyta, %s: zauważa pusty koszyk'%('reszta zrobiona' if zrob else 'reszta nieszukana'),'Koszyk w Auchan jest pusty' in tx(a),tx(a)[:300]);ok('  po zamówieniu odsyła do Planera i nie każe dodawać tego, czego nie ma',('Już zamówione' in tx(a)) and (('nic tu nie dodawaj' in tx(a) and 'tylko nowe' not in tx(a)) if zrob else ('tylko nowe' in tx(a) and Q(a,'[data-a=auto]').count()==1)),tx(a)[:300]);Q(a,'[data-a=odnowa]').click();got(a);k=kos(a);ok('  i oddaje obie rzeczy do szukania',len([1 for x in json.loads(a.evaluate("localStorage['planer.lista']"))['i']])==3 and '00297778' in k,(k,tx(a)[:200]));c.close()
  # już zamówione, a w Planerze nie odhaczone: „Tylko resztę” i „Wybieram sam” nie ruszają zapamiętanych rzeczy
  s,c,g=para();stan(g,W);a=sklep(c,lista(g));Q(a,'[data-a=odnowa]').wait_for();Q(a,'[data-a=auto]').click();got(a);ok('„Tylko resztę”: nic drugi raz','Dodane: 1 z 1' in tx(a) and len(kos(a))==1,(tx(a)[:200],kos(a)));wys(a);wroc(g);ok('  Planer bez zmian',AU(g)=={n:'k' for n in NM},AU(g));c.close()
  s,c,g=para();stan(g,W);a=sklep(c,lista(g));Q(a,'[data-a=odnowa]').wait_for();Q(a,'[data-a=hand]').click();Q(a,'[data-a=pick]').first.wait_for(timeout=20000);Q(a,'[data-a=pick]').first.click();got(a);wys(a);wroc(g);ok('„Wybieram sam”: nic drugi raz, Planer bez zmian',len(kos(a))==1 and AU(g)=={n:'k' for n in NM},(kos(a),AU(g)));c.close()
  # śmieci i wynik starszego skryptu
  s,c,g=para();stan(g,W);n0=AU(g);X(g,"(auPus({w:auW(),r:[],o:['nie_ma','__proto__',7]}),auPus({w:auW(),r:[]}),auPus({w:'inny',r:[],o:Object.keys(S.plan.au)}))||1");g.wait_for_timeout(200);ok('śmieci, starszy skrypt i inny tydzień nic nie zmieniają',AU(g)==n0,AU(g));c.close()
  b.close()
finally:srv.terminate()
print('BAD',bad);sys.exit(1 if bad else 0)
