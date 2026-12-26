# Wynik z Auchan trafia do Planera przez serwer: bez schowka, także po przerwaniu, a gdy sklep blokuje połączenie, przez stronę pośrednią.
import os,json,subprocess,time,base64,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8158','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;SK=open(T+'/sklep.html').read();H=open(R+'/index.html').read();U='http://127.0.0.1:8158/index.html';RPC='**/rest/v1/rpc/przekaz_wyslij'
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
    if uzywa:c.add_init_script("if(location.port==='8158'&&!localStorage.t){localStorage.t=1;localStorage['planer.auchan']='1';localStorage['planer.auwer']='99.0.0'}")
    c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H.replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)));c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));c.route(RPC,s.poloz)
    c.grant_permissions(['clipboard-read','clipboard-write'],origin='http://127.0.0.1:8158');c.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl');g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto(U);g.wait_for_timeout(2800);return s,c,g
  X=lambda g,s:g.evaluate('c=>__x(c)',s);IT=lambda g:X(g,"compute().map(i=>({k:i.key,n:i.name,s:i.status,au:i.au}))");Q=lambda g,s:g.locator('#planer-auchan '+s);tx=lambda g:Q(g,'.p').inner_text();KOD=lambda g:json.loads(g.evaluate("localStorage['planer.aukod']||'{}'"))
  wroc=lambda g:(g.evaluate("document.dispatchEvent(new Event('visibilitychange'))"),g.wait_for_timeout(1200))
  def arkusz(g):
    if not g.locator('#sheet [data-act=auget]').count():X(g,'sheetAuchan()');g.wait_for_timeout(300)
    g.click('#sheet [data-act=auget]')
  def sklep(c,h):
    g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:(g.url=='about:blank' and 'Access is denied for this document' in str(e)) or ok('błąd sklepu',False,str(e)));g.add_init_script('if(location.host==="zakupy.auchan.pl")document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})');g.goto('https://zakupy.auchan.pl/#'+h);g.wait_for_timeout(400);return g
  def krotka(g,ile=3):X(g,"(()=>{const st={};compute().filter(i=>i.status==='buy').slice(%d).forEach(i=>st[i.key]='got');plan({state:st})})()"%ile);g.wait_for_timeout(300)
  got=lambda g:g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000)
  s,c,g=para(uzywa=False);ok('kto nie używa Auchan, nie zakłada kodów',not s.k and 'przekaz_otworz' not in s.log,s.log);c.close()
  # cała droga bez schowka
  s,c,g=para();k=KOD(g);ok('kod czeka, zanim ktoś otworzy sklep',k.get('n') in s.k and len(k['n'])==32,k);krotka(g)
  h=X(g,"auWait(true),auCode(auUse())");z=json.loads(base64.urlsafe_b64decode(h.split('=')[1]+'==='));ok('lista niesie kod',z['h']==k['n'] and KOD(g)['c']==k['n'] and not KOD(g).get('n'),z.get('h'))
  a=sklep(c,h);Q(a,'[data-a=auto]').click();got(a);a.wait_for_selector('#planer-auchan >> text=Wynik wysłany do Planera',timeout=15000);ok('skrypt wysyła sam, przycisk znika',Q(a,'[data-a=give]').count()==0 and s.k[k['n']]['w']>=1,(s.log,tx(a)[:200]));a.screenshot(path=O+'/ps_sklep.png')
  D=dek(s.k[k['n']]['d']);wroc(g);J={i['k']:i['au'] for i in IT(g)};ok('po powrocie lista uzupełniona bez dotykania',all(J[q]==D[q][1] for q in D) and len(D)>=2,(D,J));ok('  bez strzałek, komunikat jest',g.locator('[data-act=auget]').count()==0 and ('W koszyku: %d'%sum(D[q][1]=='k' for q in D)) in g.inner_text('#toast'),g.inner_text('#toast'));ok('  Planer zna wersję skryptu',g.evaluate("localStorage['planer.auwer']")==json.loads(base64.urlsafe_b64decode(h.split('=')[1]+'==='))['s']);ok('  treść skasowana z serwera',s.k[k['n']]['d'] is None);ok('  następny kod już czeka',KOD(g).get('n') in s.k,KOD(g));g.screenshot(path=O+'/ps_planer.png')
  # ręczna zmiana w Planerze nie wraca po kolejnym wyniku z tej samej wizyty
  wk=[q for q in D if D[q][1]=='k'];X(g,"plan({au:auClear(['%s'])})"%wk[0]);g.wait_for_timeout(200)
  if len(wk)>1:
    a.evaluate("document.getElementById('planer-auchan').shadowRoot.querySelectorAll('details').forEach(d=>d.open=true)");n=D[wk[1]][3];Q(a,'li:has-text("%s") [data-a=del]'%n).first.click();a.wait_for_selector('#planer-auchan >> text=Usunięte z koszyka',timeout=30000);a.wait_for_selector('#planer-auchan >> text=Wynik wysłany do Planera',timeout=15000);wroc(g);J={i['k']:i['au'] for i in IT(g)};ok('usunięcie w sklepie dociera samo, „Na listę” zostaje',J[wk[1]]=='b' and J[wk[0]]=='',J)
  else:ok('za mało pozycji w koszyku do testu',False,D)
  c.close()
  # przerwane w połowie
  s,c,g=para();krotka(g,5);h=X(g,"auWait(true),auCode(auUse())");kd=KOD(g)['c'];a=sklep(c,h);Q(a,'[data-a=auto]').click();a.wait_for_function("Object.keys(JSON.parse(localStorage['planer.lista']).res).length>=2",timeout=60000);Q(a,'[data-a=stop]').click();a.wait_for_timeout(5000);ok('przerwane: to, co jest, i tak dochodzi',kd in s.ost and len(dek(s.ost[kd]))>=1,s.k[kd]);c.close()
  # sklep nie przepuszcza połączenia: jedno dotknięcie i strona pośrednia
  s,c,g=para();krotka(g);h=X(g,"auWait(true),auCode(auUse())");kd=KOD(g)['c'];s.dziala=False;a=sklep(c,h);Q(a,'[data-a=auto]').click();got(a);a.wait_for_timeout(3500);ok('bez połączenia: przycisk zostaje, nie udaje sukcesu',Q(a,'[data-a=give]').count()==1 and 'wysłany' not in tx(a),tx(a)[:200]);s.dziala=True
  c.route('https://dejwydsz.github.io/FoodPlaner/**',lambda r:r.fulfill(path=R+'/'+r.request.url.split('FoodPlaner/')[1].split('?')[0].split('#')[0]))
  with c.expect_page() as np:Q(a,'[data-a=give]').click()
  o=np.value;o.wait_for_selector('text=Planer ma już wynik');ok('strona pośrednia dostarcza i czyści adres',bool(s.k[kd]['d']) and '#' not in o.url,o.url);o.screenshot(path=O+'/ps_odbior.png');wroc(g);ok('  i Planer to odbiera',any(i['au'] for i in IT(g)))
  for h2,t in(('','Nie ma tu wyniku'),('#k='+'a'*32+'&planerwynik=abc','Ta lista wygasła')):
    o.goto('about:blank');o.goto('https://dejwydsz.github.io/FoodPlaner/odbior.html'+h2);o.wait_for_selector('text='+t);ok('  strona pośrednia: '+t,True)
  c.close()
  # wynik innej listy i strzałki
  s,c,g=para();X(g,"auWait(true),auUse(),render(true),1");kd=KOD(g)['c'];g.wait_for_timeout(300);s.k[kd].update(w=1,d='planerwynik='+base64.urlsafe_b64encode(json.dumps({'v':1,'w':'2020-01-01|x','r':[[IT(g)[0]['k'],'k','1','X',1,'00111111']]}).encode()).decode().rstrip('='));wroc(g);ok('wynik innej listy niczego nie zmienia',not any(i['au'] for i in IT(g)))
  g.evaluate("navigator.clipboard.writeText('nic')");arkusz(g);g.wait_for_timeout(500);t1=g.inner_text('#toast');arkusz(g);g.wait_for_timeout(500);t2=g.inner_text('#toast');ok('„Wczytaj wynik” mówi, że to inna lista',t1==t2 and 'innej listy' in t1,(t1,t2));s.k[kd].update(w=0,d=None);arkusz(g);g.wait_for_timeout(500);t1=g.inner_text('#toast');arkusz(g);g.wait_for_timeout(500);t2=g.inner_text('#toast');ok('„Wczytaj wynik”: najpierw serwer, potem schowek','jeszcze nie dotarł' in t1 and 'schowku nie ma' in t2,(t1,t2));c.close()
  # oddane na listę nie wraca samo po ponownym otwarciu sklepu (znalazł recenzent)
  s,c,g=para();krotka(g);a=sklep(c,X(g,"auCode(auUse())"));Q(a,'[data-a=auto]').click();got(a);a.wait_for_selector('#planer-auchan >> text=Wynik wysłany do Planera',timeout=15000);wroc(g);n0=sum(i['au']=='k' for i in IT(g));X(g,"plan({au:auClear(auCart().map(i=>i.key))})");g.wait_for_timeout(300);h=X(g,"auCode(auUse())");kd=KOD(g)['c'];a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+h);a.wait_for_timeout(4500);wroc(g);J=IT(g);ok('oddane na listę nie wraca samo',n0==2 and not any(i['au']=='k' for i in J) and kd not in s.ost,(n0,[i for i in J if i['au']],s.ost.get(kd)))
  Q(a,'[data-a=auto]').click();got(a);a.wait_for_selector('#planer-auchan >> text=Wynik wysłany do Planera',timeout=15000);wroc(g);ok('  a po sprawdzeniu koszyka przez automat wraca prawdziwy stan',sum(i['au']=='k' for i in IT(g))==2,IT(g))
  # ponowne otwarcie bez zmian: bez powtórzonego komunikatu
  h=X(g,"toast.t&&clearTimeout(toast.t),document.querySelector('#toast').innerHTML='',auCode(auUse())");a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+h);a.wait_for_timeout(4500);wroc(g);ok('ten sam wynik drugi raz: cisza',g.inner_text('#toast')=='',g.inner_text('#toast'))
  # same pominięte: uczciwy komunikat, a nie wina sklepu
  a.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.i.forEach(x=>l.res[x.k]={s:'skip'});l.at=l.i.length;delete l.sk;localStorage['planer.lista']=JSON.stringify(l)}");a.reload();a.wait_for_timeout(500);Q(a,'[data-a=open]').click();Q(a,'[data-a=give]').click();a.wait_for_timeout(300);ok('nic do przekazania: mówi to wprost','Nie ma jeszcze czego przekazać' in tx(a),tx(a)[:200]);c.close()
  # „Cofnij” przy pozycji z braków i wynik wczytany dwiema drogami: oddane na listę nie wraca (znalazł recenzent)
  enc2=lambda g,r:'planerwynik='+base64.urlsafe_b64encode(json.dumps({'v':1,'w':X(g,'auW()'),'r':r}).encode()).decode().rstrip('=')
  s,c,g=para();krotka(g);I=X(g,"compute().filter(i=>i.status==='buy').map(i=>({k:i.key,l:auL(i)}))");X(g,"plan({au:{'%s':{s:'b',l:auL(compute().find(i=>i.key==='%s')),wk:startStr(),n:'',q:0,id:''}}})"%(I[0]['k'],I[0]['k']));g.wait_for_timeout(300);id0=X(g,'auId(auItems().map(i=>[i.key]))');X(g,"auUse()");kd=KOD(g)['c'];s.k[kd].update(w=1,d=enc2(g,[[I[0]['k'],'k',I[0]['l'],'Filet',1,'00111111']]));wroc(g);j1=[i['au'] for i in IT(g) if i['k']==I[0]['k']];g.click('#toast button');g.wait_for_timeout(400);j2=[i['au'] for i in IT(g) if i['k']==I[0]['k']];ok('„Cofnij” wraca do braku i zmienia numer listy',j1==['k'] and j2==['b'] and X(g,'auId(auItems().map(i=>[i.key]))')!=id0,(j1,j2));c.close()
  s,c,g=para();krotka(g);I=X(g,"compute().filter(i=>i.status==='buy').map(i=>({k:i.key,l:auL(i)}))");X(g,"auUse()");kd=KOD(g)['c'];R1=[I[0]['k'],'k',I[0]['l'],'Filet',1,'00111111'];R2=[I[1]['k'],'k',I[1]['l'],'Drugi',1,'00222222'];wsad=enc2(g,[R1]);X(g,"auTake(auRead('%s'))&&1"%wsad);g.wait_for_timeout(300);s.k[kd].update(w=1,d=wsad);wroc(g);X(g,"plan({au:auClear(['%s'])})"%I[0]['k']);g.wait_for_timeout(200);s.k[kd].update(w=2,d=enc2(g,[R1,R2]));wroc(g);J={i['k']:i['au'] for i in IT(g)};ok('wynik ze schowka i z serwera: „Na listę” zostaje',J[I[0]['k']]=='' and J[I[1]['k']]=='k',J);c.close()
  # dwie porcje pod rząd: „Cofnij” cofa obie
  s,c,g=para();krotka(g);X(g,"auUse()");kd=KOD(g)['c'];s.k[kd].update(w=1,d=enc2(g,[R1]));wroc(g);s.k[kd].update(w=2,d=enc2(g,[R1,R2]));wroc(g);n=sum(i['au']=='k' for i in IT(g));g.click('#toast button');g.wait_for_timeout(400);ok('dwie porcje: „Cofnij” cofa to, co podaje komunikat',n==2 and not any(i['au']=='k' for i in IT(g)),(n,IT(g)[:3]));c.close()
  # zmieniona ilość: komunikat i strzałki zostają
  s,c,g=para();krotka(g);X(g,"auWait(true),auUse(),render(true),1");kd=KOD(g)['c'];g.wait_for_timeout(300);I=[i for i in IT(g) if i['s']=='buy'];enc=lambda r:'planerwynik='+base64.urlsafe_b64encode(json.dumps({'v':1,'f':1,'w':X(g,'auW()'),'r':r}).encode()).decode().rstrip('=');s.k[kd].update(w=1,d=enc([[I[0]['k'],'k','inna ilość','Coś',1,'00111111']]));wroc(g);ok('zmieniona ilość: mówi o tym i nic nie zmienia','Lista zmieniła się' in g.inner_text('#toast') and not any(i['au'] for i in IT(g)),g.inner_text('#toast'));c.close()
  # dotknięcie „Przekaż” w trakcie wysyłki
  s,c,g=para();krotka(g);a=sklep(c,X(g,"auCode(auUse())"));Q(a,'[data-a=auto]').click();got(a);a.wait_for_selector('#planer-auchan >> text=Wynik wysłany do Planera',timeout=15000);s.ost={};a.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);delete l.sk;localStorage['planer.lista']=JSON.stringify(l)}");a.reload();a.wait_for_timeout(500);a.evaluate("()=>{const f=window.fetch;window.fetch=(...x)=>new Promise(r=>setTimeout(()=>r(f(...x)),2500))}");Q(a,'[data-a=open]').click();Q(a,'[data-a=give]').click();Q(a,'[data-a=give]').click();a.wait_for_timeout(400);x0=tx(a);a.wait_for_timeout(5000);x=a.evaluate("document.getElementById('planer-auchan').shadowRoot.textContent");ok('dotknięcie w trakcie wysyłki: bez fałszywego błędu','Wysyłam wynik' in x0 and 'nie wypuściła' not in x and 'Wysyłam' not in x and len(s.ost)==1,(x0[:200],x[-300:]));c.close()
  # inne konto na tym samym telefonie nie używa cudzego kodu
  s,c,g=para();g.evaluate("localStorage['sb-x-auth-token']=JSON.stringify({access_token:'t',user:{id:'inny'}})");ok('kod należy do konta',X(g,'JSON.stringify(auKod())')=='{}');c.close()
  # bez zasięgu przy otwieraniu: lista bez kodu, stary sposób działa
  s,c,g=para();g.evaluate("localStorage.removeItem('planer.aukod')");z=json.loads(base64.urlsafe_b64decode(X(g,"auWait(true),auCode(auUse())").split('=')[1]+'==='));X(g,'render(true)||1');g.wait_for_timeout(300);ok('bez kodu lista jedzie po staremu i są strzałki','h' not in z and g.locator('.au2 [data-act=auget]').count()==1);X(g,"auKod({n:'n'.repeat(32),na:Date.now()})&&auUse()&&render(true)||1");g.wait_for_timeout(300);ok('  z kodem strzałek nie ma, koszyk zostaje',g.locator('.au2').count()==0 and g.locator('[data-act=auopen]').count()==1);c.close()
  for w,sch in((320,'dark'),):
    s,c,g=para(w,sch);krotka(g);a=sklep(c,X(g,"auCode(auUse())"));a.set_viewport_size({'width':w,'height':568});Q(a,'[data-a=auto]').click();got(a);a.wait_for_selector('#planer-auchan >> text=Wynik wysłany do Planera',timeout=15000);a.screenshot(path=O+'/ps_320.png');c.close()
  b.close()
finally:srv.terminate()
print('BAD',bad);sys.exit(1 if bad else 0)
