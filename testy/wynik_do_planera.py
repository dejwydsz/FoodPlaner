# Wynik z Auchan w Planerze: skrypt kopiuje, Planer wczytuje; „w koszyku”, „nie znaleziono”, zamówione, cofanie.
import os,json,subprocess,time,base64
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8154','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');SK=open(T+'/sklep.html').read();H=open(R+'/index.html').read();U='http://127.0.0.1:8154/index.html'
enc=lambda j,p='planerwynik=':p+base64.urlsafe_b64encode(json.dumps(j).encode()).decode().rstrip('=')
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def planer(w=393,sch='dark'):
    c=b.new_context(viewport={'width':w,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme=sch);c.add_init_script(path=T+'/atrapa.js');c.add_init_script("if(location.port==='8154'&&!localStorage.t){localStorage.t=1;localStorage['planer.auchan']='1';localStorage['planer.auwer']='99.0.0'}")
    c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H.replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)));c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK))
    c.grant_permissions(['clipboard-read','clipboard-write'],origin='http://127.0.0.1:8154');g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto(U);g.wait_for_timeout(2300);return g
  W=lambda g,n=450:g.wait_for_timeout(n);X=lambda g,s:g.evaluate('c=>__x(c)',s);IT=lambda g:X(g,"compute().map(i=>({k:i.key,n:i.name,s:i.status,au:i.au,l:auL(i)}))")
  def wklej(g,t):g.evaluate('t=>navigator.clipboard.writeText(t)',t);X(g,'auWait(true);render(true);1');W(g,200);g.click('[data-act=auget]');W(g)
  g=planer();dz=X(g,'auW()');I=[i for i in IT(g) if i['s']=='buy'];n=len(I);ok('na początku nic nie jest w koszyku',n>8 and not any(i['au'] for i in I) and g.locator('[data-act=auopenk]').count()==0)
  # przejście do sklepu i powrót
  ok('bez wyjścia do sklepu nie ma zachęty',g.locator('[data-act=auget]').count()==0)
  r=[[I[0]['k'],'k',I[0]['l'],'Produkt pierwszy 1 kg',2,'00111111'],[I[1]['k'],'k',I[1]['l'],'Produkt drugi',1,'00222222'],[I[2]['k'],'b',I[2]['l'],''],[I[3]['k'],'b',I[3]['l'],'Coś niedostępnego'],[I[4]['k'],'k','inna ilość','Nieaktualne',1,'00333333'],['p_nie_ma','k','1','Obce',1,'00444444'],['__proto__','k','1','x',1,'1'],'śmieć']
  wklej(g,enc({'v':1,'w':dz,'r':r}));J={i['k']:i for i in IT(g)}
  ok('w koszyku dwa, nie znaleziono dwóch',[J[I[k]['k']]['au'] for k in range(5)]==['k','k','b','b',''],[J[I[k]['k']] for k in range(5)]);t=g.inner_text('#toast');ok('  komunikat z liczbami','W koszyku: 2' in t and 'nie znaleziono: 2' in t and 'zmieniona ilość: 1' in t,t)
  v=g.inner_text('#view');ok('  znaczniki na liście','nie znaleziono w Auchan' in v and 'niedostępne w Auchan' in v and 'W KOSZYKU AUCHAN' in v.upper());ok('  zachęta znika',g.locator('[data-act=auget]').count()==0)
  ok('  status „kupione” nietknięty',all(J[i['k']]['s']=='buy' for i in I));nazwy=[e.strip() for e in g.locator('ul.list [data-act=open] .nm').all_inner_texts()];ok('  pozycji z koszyka nie ma w działach',I[0]['n'] not in nazwy and I[2]['n'] in nazwy,nazwy[:5])
  g.click('[data-act=auopenk]');W(g);v=g.inner_text('#view');ok('grupa pokazuje produkt i sztuki','Produkt pierwszy 1 kg × 2' in v,v[-600:]);ok('  nic nie wystaje',g.evaluate('document.documentElement.scrollWidth<=innerWidth'));g.locator('[data-act=audone]').scroll_into_view_if_needed();g.screenshot(path=O+'/wk1.png')
  # kolejne wyjście do sklepu zabiera tylko resztę i mówi, co zajęte
  j=json.loads(g.evaluate("()=>{const t=__x('auCode()').slice(7).replace(/-/g,'+').replace(/_/g,'/');return new TextDecoder().decode(Uint8Array.from(atob(t),c=>c.charCodeAt(0)))}"));ks=[x[0] for x in j['i']];ok('do sklepu jedzie tylko reszta',len(ks)==n-2 and I[0]['k'] not in ks and I[2]['k'] in ks,(len(ks),n));ok('  z zajętymi sztukami',sorted(j['b'])==[['00111111',2],['00222222',1]],j.get('b'))
  X(g,'S.auOpen=false;1');g.reload();W(g,2300);ok('po ponownym otwarciu zostaje',sum(i['au']=='k' for i in IT(g))==2)
  # pojedynczy powrót na listę, zmiana ilości, zwykłe odhaczenie
  g.click('[data-act=auopenk]');W(g);g.locator('[data-act=auback]').first.click();W(g);ok('„Na listę” cofa jedną',sum(i['au']=='k' for i in IT(g))==1)
  wklej(g,enc({'v':1,'w':dz,'r':r}));X(g,"setOvr('"+I[0]['k']+"',99,1);1");W(g);ok('zmieniona ilość wraca na listę',[i['au'] for i in IT(g) if i['k']==I[0]['k']]==[''],[i for i in IT(g) if i['k']==I[0]['k']]);X(g,"setOvr('"+I[0]['k']+"',0,1);1");W(g);ok('  a po przywróceniu znów jest w koszyku',[i['au'] for i in IT(g) if i['k']==I[0]['k']]==['k'])
  X(g,"setStatus('"+I[2]['k']+"','got');1");W(g);X(g,"setStatus('"+I[2]['k']+"','buy');1");W(g);ok('odhaczenie zdejmuje „nie znaleziono”',[i['au'] for i in IT(g) if i['k']==I[2]['k']]==[''])
  # wyczyść i zamówione, oba z cofaniem
  s0=IT(g);X(g,'S.auOpen=true;render(true);1');g.click('[data-act=auclr]');W(g);ok('„Oddaj wszystko” oddaje wszystko na listę',not any(i['au']=='k' for i in IT(g)));g.click('#toast [data-act=undo]');W(g);ok('  cofnięcie',IT(g)==s0)
  c0=X(g,"JSON.stringify(Object.keys(S.products).map(k=>[k,(S.products[k].cycle||{}).last||null]))");g.click('[data-act=audone]');W(g);K={i['k']:i for i in IT(g)};ok('„Zamówione” odhacza całą grupę',all(K.get(I[k]['k'],{'s':'got'})['s']=='got' for k in(0,1)) and not any(i['au']=='k' for i in K.values()),[K.get(I[k]['k']) for k in(0,1)]);g.click('#toast [data-act=undo]');W(g);ok('  cofnięcie razem z cyklem',IT(g)==s0 and X(g,"JSON.stringify(Object.keys(S.products).map(k=>[k,(S.products[k].cycle||{}).last||null]))")==c0)
  # złe dane ze schowka
  for nz,t,m in(('pusty tekst','cokolwiek','Nie ma czego wczytać'),('lista zamiast wyniku',X(g,'auCode()'),'Nie ma czego wczytać'),('uszkodzony','planerwynik=%%%','Nie ma czego wczytać'),('obcy wynik',enc({'v':1,'w':dz,'r':[['p_zzz','k','1','x',1,'1']]}),'nie pasuje')):
    wklej(g,t);q=g.inner_text('#toast');ok('schowek: '+nz,m in q and IT(g)==s0,q)
  wklej(g,enc({'v':1,'w':dz,'r':[[I[5]['k'],'k',I[5]['l'],'<img src=x onerror=window.zle=1>',1,'"><b>']]}));ok('schowek: znaczniki nie działają',not g.evaluate('window.zle') and X(g,"S.plan.au['"+I[5]['k']+"'].id")=='')
  for nz,w0 in(('wynik z zeszłego tygodnia','2026-01-05'),('wynik bez daty listy',None),('ten sam tydzień, ale lista pobrana od nowa',dz.split('|')[0]+'|2026-01-05T10:00:00.000Z')):
    q0=IT(g);wklej(g,enc({'v':1,**({'w':w0} if w0 else {}),'r':[[i['k'],'k',i['l'],'x',1,'00111111'] for i in I]}));ok('schowek: '+nz+' odrzucony','innej listy' in g.inner_text('#toast') and IT(g)==q0,g.inner_text('#toast'))
  X(g,"S.canWrite=false;render(true);1");g.click('[data-act=audone]');W(g);ok('podgląd bez zapisu: „Zamówione” nic nie zmienia','podgląd' in g.inner_text('#toast') and IT(g)==q0);X(g,"S.canWrite=true;render(true);1")
  # nowy tydzień czyści
  X(g,'newWeek();1');W(g);ok('nowy tydzień: czysto',X(g,"Object.keys(S.plan.au||{}).length")==0 or not any(i['au'] for i in IT(g)));g.context.close()
  for w,s in((320,'dark'),(393,'light')):
    g=planer(w,s);dz=X(g,'auW()');I2=[i for i in IT(g) if i['s']=='buy'];wklej(g,enc({'v':1,'w':dz,'r':[[I2[k]['k'],'k' if k%3 else 'b',I2[k]['l'],'Pomidory krojone w soku pomidorowym Auchan 400 g' if k%3 else '',2,'0011111'+str(k)] for k in range(8)]}));X(g,'auWait(true);S.auOpen=true;render(true);1');W(g,4500);ok('wygląd '+str(w),g.evaluate('document.documentElement.scrollWidth<=innerWidth'));g.screenshot(path=O+'/wk_'+str(w)+'.png',full_page=True);g.locator('.aukr').first.evaluate('e=>window.scrollTo(0,e.getBoundingClientRect().top+scrollY-300)');W(g);g.screenshot(path=O+'/wg_'+str(w)+'.png');g.context.close()
  if os.environ.get("KROTKO"):raise SystemExit(print("BAD",bad))
  # cała droga: Planer, sklep, Planer
  def stan(h):# koniec pracy albo przerwanie po kilku pustych wynikach (atrapa sklepu nie ma wszystkiego): wtedy „Co już mam”
    h.wait_for_function("()=>{const r=document.querySelector('#planer-auchan').shadowRoot;return !r.querySelector('.z')&&(r.querySelector('[data-a=give]')||r.querySelector('[data-a=sum]:not([disabled])'))}",timeout=150000);h.wait_for_timeout(300)
    if not h.locator('#planer-auchan [data-a=give]').count():h.locator('#planer-auchan [data-a=sum]').click();h.wait_for_timeout(200)
  g=planer();c=g.context;c.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl');kod=X(g,'auCode()');h=c.new_page();h.add_init_script("if(location.host==='zakupy.auchan.pl')document.addEventListener('DOMContentLoaded',()=>{"+JS+"\n})");h.goto('https://zakupy.auchan.pl/#'+kod);h.wait_for_timeout(400);h.locator('#planer-auchan [data-a=auto]').click();stan(h);h.locator('#planer-auchan [data-a=give]').click();h.wait_for_timeout(400);ok('sklep: skopiowane','Wróć do Planera' in h.locator('#planer-auchan .p').inner_text());h.screenshot(path=O+'/wk2.png');D=json.loads(h.evaluate("localStorage['planer.lista']"));B=json.loads(h.evaluate("sessionStorage.b||'{}'"));g.bring_to_front();X(g,'auWait(true);render(true);1');g.click('[data-act=auget]');W(g,700)
  ok('  wynik niesie tydzień listy',D.get('w')==X(g,'auW()'),D.get('w'))
  # to samo po przerwaniu: prosto z ekranu, bez „Co już mam”, i po blokadzie 403
  h3=c.new_page();h3.add_init_script("if(location.host==='zakupy.auchan.pl'){if(!sessionStorage.t){sessionStorage.t=1;localStorage.removeItem('planer.lista')}document.addEventListener('DOMContentLoaded',()=>{"+JS+"\n})}");h3.goto('https://zakupy.auchan.pl/#'+kod);h3.wait_for_timeout(400);h3.evaluate("sessionStorage.blok403=4");h3.locator('#planer-auchan [data-a=auto]').click();h3.wait_for_selector('#planer-auchan >> text=wstrzymał na jakiś czas',timeout=60000);h3.locator('#planer-auchan [data-a=give]').click();h3.wait_for_timeout(400);ok('po blokadzie: przekazuje to, co zdążył','strzałek obok koszyka' in h3.locator('#planer-auchan .p').inner_text() and h3.evaluate('navigator.clipboard.readText()').startswith('planerwynik='));h3.evaluate("sessionStorage.removeItem('blok403')");h3.reload();h3.wait_for_timeout(500);h3.locator('#planer-auchan [data-a=open]').click() if h3.locator('#planer-auchan [data-a=open]').count() else None;h3.evaluate("navigator.clipboard.writeText('x')")
  if not h3.locator('#planer-auchan [data-a=give]').count():h3.locator('#planer-auchan [data-a=sum]').click();h3.wait_for_timeout(200)
  h3.locator('#planer-auchan [data-a=give]').click();h3.wait_for_timeout(400);ok('  po ponownym otwarciu strony też',h3.evaluate('navigator.clipboard.readText()').startswith('planerwynik='));h3.close()
  z={x['k']:'' for x in D['i']};z.update({k:('k' if v['s']=='ok' else 'b' if v['s']=='brak' and v.get('c',0)>0 and not v.get('nd') else '') for k,v in D['res'].items()});w={i['k']:i['au'] for i in IT(g) if i['s']=='buy'};ok('Planer pokazuje dokładnie to, co sklep',w==z and 'k' in z.values(),{k:(z.get(k),w.get(k)) for k in set(z)|set(w) if z.get(k)!=w.get(k)})
  # drugie wejście po częściowym wyniku: nic się nie dubluje
  h.close();h=c.new_page();h.add_init_script("if(location.host==='zakupy.auchan.pl'){sessionStorage.b=sessionStorage.b||'"+json.dumps(B)+"';document.addEventListener('DOMContentLoaded',()=>{"+JS+"\n})}");h.goto('https://zakupy.auchan.pl/#'+X(g,'auCode()'));h.wait_for_timeout(400)
  if sum(v=='b' for v in z.values()):
    h.locator('#planer-auchan [data-a=auto]').click();stan(h);ok('drugie wejście niczego nie dubluje',json.loads(h.evaluate("sessionStorage.b"))==B,(h.evaluate("sessionStorage.b"),B))
  b.close()
finally:srv.terminate()
print('BAD',bad)
