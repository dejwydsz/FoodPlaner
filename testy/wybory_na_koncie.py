# Zapamiętane wybory z Auchan są na koncie domu: skrypt odsyła je z wynikiem, a dostaje z listą. Nowsza zmiana wygrywa.
import os,json,subprocess,time,base64,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8161','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;import panel;JS=panel.odkryj(JS);SK=open(T+'/sklep.html').read();H=open(R+'/index.html').read();U='http://127.0.0.1:8161/index.html';RPC='**/rest/v1/rpc/przekaz_wyslij'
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
    if uzywa:c.add_init_script("if(location.port==='8161'&&!localStorage.t){localStorage.t=1;localStorage['planer.auchan']='1';localStorage['planer.auwer']='99.0.0'}")
    c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H.replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)));c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));c.route(RPC,s.poloz)
    c.grant_permissions(['clipboard-read','clipboard-write'],origin='http://127.0.0.1:8161');c.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl');g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto(U);g.wait_for_timeout(2800);return s,c,g
  X=lambda g,s:g.evaluate('c=>__x(c)',s);IT=lambda g:X(g,"compute().map(i=>({k:i.key,n:i.name,s:i.status,au:i.au}))");Q=lambda g,s:g.locator('#planer-auchan '+s);tx=lambda g:Q(g,'.p').inner_text();KOD=lambda g:json.loads(g.evaluate("localStorage['planer.aukod']||'{}'"))
  wroc=lambda g:(g.evaluate("document.dispatchEvent(new Event('visibilitychange'))"),g.wait_for_timeout(1200))
  def arkusz(g):
    if not g.locator('#sheet [data-act=auget]').count():X(g,'sheetAuchan()');g.wait_for_timeout(300)
    g.click('#sheet [data-act=auget]')
  def sklep(c,h):
    g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:(g.url=='about:blank' and 'Access is denied for this document' in str(e)) or ok('błąd sklepu',False,str(e)));g.add_init_script('if(location.host==="zakupy.auchan.pl")document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})');g.goto('https://zakupy.auchan.pl/#'+h);g.wait_for_timeout(400);return g
  def krotka(g,ile=3):X(g,"(()=>{const st={};compute().filter(i=>i.status==='buy').slice(%d).forEach(i=>st[i.key]='got');plan({state:st})})()"%ile);g.wait_for_timeout(300)
  got=lambda g:g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000)
  UJ=lambda h:json.loads(base64.urlsafe_b64decode(h.split('=')[1]+'==='));LS=lambda a,k:json.loads(a.evaluate("k=>localStorage[k]||'{}'",k));AW=lambda g:json.loads(X(g,'JSON.stringify(S.auw||{})'));SRV=lambda g:g.evaluate("window.__srv('catalog/products').auw||{}")
  lista=lambda g:X(g,"auWait(true),auCode(auUse())");kosz0=lambda a:a.evaluate("sessionStorage.b='{}'")
  otw=lambda a:None;wys=lambda a:(a.wait_for_timeout(300),a.wait_for_selector('#planer-auchan >> text=Lista w Planerze uzupełni się sama',timeout=20000))
  def tylko(g,n):X(g,"(()=>{const st={};compute().forEach(i=>st[i.key]=i.name===%s?'buy':'got');plan({state:st,au:auClear(compute().filter(i=>i.name===%s).map(i=>i.key))})})()"%(json.dumps(n),json.dumps(n)));g.wait_for_timeout(300)
  s,c,g=para();NM='Śmietanka 30%';J=IT(g);ok('jest pozycja do testu',any(i['n']==NM for i in J),[i['n'] for i in J]);K=[i['k'] for i in J if i['n']==NM][0];tylko(g,NM)
  h=lista(g);ok('bez wyborów lista ich nie niesie',UJ(h)['y']==[],UJ(h));a=sklep(c,h);Q(a,'[data-a=auto]').click();got(a);wys(a);otw(a);B=list(json.loads(a.evaluate('sessionStorage.b')))[0]
  Q(a,'li:has-text("%s") [data-a=swap]'%NM).first.click();Q(a,'[data-a=pick][data-i="00522523"]').wait_for(timeout=20000);Q(a,'[data-a=pick][data-i="00522523"]').click();got(a);wys(a);wroc(g);ok('sam wybór nie idzie na konto',AW(g)=={},AW(g))
  Q(a,'.e [data-a=mem][data-j="1"]').click();a.wait_for_timeout(2500);wys(a);wroc(g);ok('potwierdzony wybór trafia na konto domu',AW(g).get(K,{}).get('w',{}).get('id')=='00522523' and not SRV(g)[K].get('z'),AW(g))
  # drugi telefon: pusty Safari, ta sama lista domu
  czysc=lambda a:a.evaluate("['planer.wybory','planer.zapas','planer.wyboryczas','planer.lista'].forEach(k=>localStorage.removeItem(k))")
  czysc(a);kosz0(a);a.close();tylko(g,NM);h=lista(g);ok('lista niesie wybór',UJ(h)['y'][0][0]==K and UJ(h)['y'][0][1][0]=='00522523',UJ(h)['y']);a=sklep(c,h);Q(a,'[data-a=auto]').click();got(a);ok('drugi telefon bierze wybór z konta',list(json.loads(a.evaluate('sessionStorage.b')))==['00522523'],a.evaluate('sessionStorage.b'));wys(a);D=UJ(s.ost[KOD(g)['c']]);ok('  nic nowego nie odsyła',D['y']==[],D['y'])
  # zapomnienie w sklepie wraca na konto; przeładowanie sklepu ze starą listą go nie cofa
  otw(a);Q(a,'[data-a=zap]').click();a.wait_for_timeout(2500);wys(a);a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+h);a.wait_for_timeout(500);ok('stara lista nie przywraca zapomnianego',LS(a,'planer.wybory')=={},LS(a,'planer.wybory'));wroc(g);ok('„Zapomnij” w sklepie kasuje na koncie',AW(g)[K]['w'] is None,AW(g))
  # Ustawienia: podgląd, kasowanie, cofnięcie
  X(g,"upd('catalog/products',{auw:{[%s]:{w:{id:'00522523',n:'Śmietanka kremowa 30%% Zott 200 g',q:'',r:0},z:{id:'00606871',n:'Śmietanka UHT 30%% Łaciata 250 ml z bardzo długą nazwą do zawinięcia',q:'',r:0},wt:Date.now(),zt:Date.now()}}})&&1"%json.dumps(K));g.wait_for_timeout(400);X(g,'sheetAuchan()');g.wait_for_timeout(500);g.click('#auwd summary');g.wait_for_timeout(300);x=g.inner_text('#auwd');ok('Ustawienia pokazują oba wybory','Zapamiętane wybory (1)' in x and 'Zott' in x and 'Zamiennik: Śmietanka UHT' in x,x);g.locator('#auwd').scroll_into_view_if_needed();g.screenshot(path=O+'/konto_wybory.png')
  VP=g.viewport_size;g.set_viewport_size({'width':VP['width'],'height':520});g.wait_for_timeout(200)
  g.locator('#auwd').evaluate("e=>e.closest('.panel').scrollTop=120");sc=g.evaluate("document.querySelector('#sheet .panel').scrollTop")
  g.locator('#auwd [data-j=w]').evaluate('e=>e.click()');g.wait_for_timeout(500);ok('  „Zapomnij” kasuje tylko jeden',AW(g)[K]['w'] is None and AW(g)[K]['z']['id']=='00606871' and SRV(g)[K]['w'] is None,AW(g));ok('  lista nadal otwarta','Zott' not in g.inner_text('#auwd'));ok('  widok nie skacze na górę',g.evaluate("document.querySelector('#sheet .panel').scrollTop")==sc and sc>0,(sc,g.evaluate("(()=>{const p=document.querySelector('#sheet .panel');return [p.scrollTop,p.scrollHeight,p.clientHeight]})()")));g.click('#toast button');g.wait_for_timeout(500);ok('  Cofnij przywraca',AW(g)[K]['w']['id']=='00522523' and SRV(g)[K]['w']['id']=='00522523',AW(g));X(g,'closeSheet()||1')
  tylko(g,NM);a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+lista(g));a.wait_for_timeout(500);ok('zmiana z Ustawień dociera do skryptu',LS(a,'planer.wybory').get(K,{}).get('id')=='00522523' and LS(a,'planer.zapas').get(K,{}).get('id')=='00606871',(LS(a,'planer.wybory'),LS(a,'planer.zapas')))
  # nowszy wybór na telefonie nie ginie przez starszy z konta
  a.evaluate("k=>{localStorage['planer.wybory']=JSON.stringify({[k]:{id:'00794095',n:'Śmietanka UHT 30% Auchan 500 ml'}});localStorage['planer.wyboryczas']=JSON.stringify({[k]:{w:Date.now()}});sessionStorage.b='{}'}",K);X(g,'plan({extras:{}})&&1');a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+lista(g));a.wait_for_timeout(500);ok('nowszy z telefonu wygrywa ze starszym z konta',LS(a,'planer.wybory')[K]['id']=='00794095');a.wait_for_timeout(2500);wroc(g);ok('  i trafia na konto nawet bez szukania',AW(g)[K]['w']['id']=='00794095',(AW(g),s.log[-4:]));c.close()
  # wybory sprzed tej wersji (bez daty) przechodzą na konto, ale nie nadpisują tego, co tam jest
  s,c,g=para();tylko(g,NM);a=c.new_page();a.goto('https://zakupy.auchan.pl/');a.evaluate("k=>{localStorage['planer.wybory']=JSON.stringify({[k]:{id:'00522523',n:'Śmietanka kremowa 30% Zott 200 g',r:.5}})}",K);a.close();a=sklep(c,lista(g));Q(a,'[data-a=auto]').click();got(a);wys(a);wroc(g);ok('stary zapis z telefonu przechodzi na konto',AW(g).get(K,{}).get('w',{}).get('id')=='00522523' and AW(g)[K]['w']['r']==.5,AW(g))
  a.evaluate("k=>{localStorage['planer.wybory']=JSON.stringify({[k]:{id:'00794095',n:'Inna'}});localStorage.removeItem('planer.wyboryczas')}",K);X(g,"upd('catalog/products',{auw:{[%s]:{wt:5}}})&&1"%json.dumps(K));tylko(g,NM);a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+lista(g));a.wait_for_timeout(400);ok('  konto wygrywa z zapisem bez daty',LS(a,'planer.wybory')[K]['id']=='00522523',LS(a,'planer.wybory'))
  # dwa telefony naraz, oba ze starą listą: pierwszy wybór jednego i zamiennik drugiego nie kasują się nawzajem
  X(g,"upd('catalog/products',{auw:{[%s]:{w:null,wt:10,z:null,zt:10}}})&&1"%json.dumps(K));g.wait_for_timeout(200)
  WY=lambda y:X(g,"auWy({y:[%s]})"%json.dumps(y));T1=X(g,'Date.now()')-5000
  WY([K,['00522523','X','',0],T1,0,0]);WY([K,0,10,['00794095','Y','',0],T1+2000]);g.wait_for_timeout(200);ok('dwa telefony: pierwszy wybór i zamiennik zostają oba',(AW(g)[K]['w'] or {}).get('id')=='00522523' and AW(g)[K]['z']['id']=='00794095',AW(g)[K])
  X(g,"upd('catalog/products',{auw:{[%s]:{w:{id:'00522523',n:'X',q:'',r:0},wt:20,z:null,zt:0}}})&&1"%json.dumps(K));a.evaluate("k=>{localStorage['planer.zapas']=JSON.stringify({[k]:{id:'00794095',n:'Y'}});localStorage['planer.wybory']='{}';localStorage.removeItem('planer.wyboryczas')}",K);tylko(g,NM);a.goto('about:blank');a.goto('https://zakupy.auchan.pl/#'+lista(g));a.wait_for_timeout(400);ok('stary zamiennik bez daty nie ginie, gdy konto ma tylko pierwszy wybór',LS(a,'planer.zapas').get(K,{}).get('id')=='00794095' and LS(a,'planer.wybory').get(K,{}).get('id')=='00522523',(LS(a,'planer.zapas'),LS(a,'planer.wybory')))
  # konto z datą z przyszłości (inny telefon źle ustawiony): zmiana i tak wchodzi, a powtórka tego samego nic nie zapisuje
  F=X(g,'Date.now()')+600000;X(g,"upd('catalog/products',{auw:{[%s]:{wt:%d}}})&&1"%(json.dumps(K),F));y=[K,['00606871','Z','',0],F+1,0,0];n1=WY(y);g.wait_for_timeout(200);n2=WY(y);ok('różne zegary: zmiana wchodzi raz',AW(g)[K]['w']['id']=='00606871' and n1==1 and n2==0,(n1,n2,AW(g)[K]))
  # śmieci i starszy skrypt
  n0=AW(g);X(g,"auWy({y:[['p_nie_ma',['00111111','x','',0],Date.now(),0,0],['__proto__',['00111111','x','',0],Date.now(),0,0],[%s,['<b>','x'],0,0,0],7,null]})||1"%json.dumps(K));X(g,"auWy({r:[]})||1");g.wait_for_timeout(200);ok('śmieci i wynik starszego skryptu niczego nie zmieniają',AW(g)==n0,AW(g));X(g,"(S.canWrite=false,auWy({y:[[%s,0,Date.now(),0,Date.now()]]}))||1"%json.dumps(K));g.wait_for_timeout(200);ok('podgląd nie zapisuje',AW(g)==n0);c.close()
  s,c,g=para(320,'dark');X(g,"upd('catalog/products',{auw:{[%s]:{w:{id:'00522523',n:'Śmietanka kremowa 30%% Zott 200 g',q:'',r:0},wt:9}}})&&1"%json.dumps(K));g.wait_for_timeout(400);X(g,'sheetAuchan()');g.wait_for_timeout(500);g.click('#auwd summary');z=g.evaluate("[...document.querySelectorAll('#auwd .btn')].map(b=>{const r=b.getBoundingClientRect();return [r.height,r.right<=innerWidth]})");ok('320 px: przyciski 44 px, nic nie wystaje',all(q[0]>=44 and q[1] for q in z),z);g.locator('#auwd').scroll_into_view_if_needed();g.screenshot(path=O+'/konto_wybory_320.png');c.close()
  b.close()
finally:srv.terminate()
print('BAD',bad);sys.exit(1 if bad else 0)
