# Edycja przepisu: układ składników po zmianie ilości, liczba porcji i przeliczanie w obie strony.
import os,json,subprocess,time,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8161','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)
ING=[{'p':'filet','q':400,'u':'g'},{'p':'sol','q':0,'u':'do smaku'},{'p':'pomkokt','q':200,'u':'g'},{'p':'marchew','q':1,'u':'szt.'}]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def nowa(w=393,sch='dark'):
    c=b.new_context(viewport={'width':w,'height':852 if w>330 else 568},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme=sch);c.add_init_script(path=T+'/atrapa.js');c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8161/index.html');g.wait_for_timeout(2500);return c,g
  X=lambda g,s:g.evaluate('c=>__x(c)',s)
  def otworz(g,por=3):
    X(g,"(S.recipes=Object.assign({},S.recipes),S.recipes.tst={t:'Kurczak z bobem',meal:'obiad',days:2,m:1,por:%s,src:'własny',ing:%s},sheetRecipe('tst'),1)"%(json.dumps(por),json.dumps(ING)));g.wait_for_timeout(400)
  il=lambda g:g.evaluate("[...document.querySelectorAll('[data-qi]')].map(e=>e.value)")
  def zapis(g):
    X(g,"(window.__zap=null,recp=function(i,f){window.__zap=f;S.recipes[i]=Object.assign({},S.recipes[i],f);return Promise.resolve()},1)");g.click('[data-act=saver]');g.wait_for_timeout(300);return g.evaluate('window.__zap')
  UK="""()=>{const P=document.querySelector('#sheet .panel').getBoundingClientRect();return [...document.querySelectorAll('.ing')].map(r=>{const n=r.querySelector('.nm').getBoundingClientRect(),b=[...r.querySelectorAll('input,select,button:not([hidden])')].map(e=>e.getBoundingClientRect());return {nw:n.width,nh:n.height,poza:b.some(q=>q.right>P.right||q.left<P.left),na:b.some(q=>q.left<n.right-1&&q.right>n.left+1&&q.top<n.bottom-1&&q.bottom>n.top+1),h:r.offsetHeight}})}"""
  for w,sch in((393,'dark'),(320,'light'),(375,'light')):
    c,g=nowa(w,sch);otworz(g);u0=g.evaluate(UK);g.fill('[data-qi="0"]','800');g.fill('[data-qi="2"]','350');g.wait_for_timeout(150);u=g.evaluate(UK)
    ok('%d po zmianie ilości nazwa ma miejsce, nic na nic nie nachodzi'%w,all(x['nw']>=70 and x['nh']<=75 and not x['poza'] and not x['na'] for x in u),u);ok('  nazwa ma tyle miejsca, co przed zmianą',[x['nw'] for x in u]==[x['nw'] for x in u0],(u0,u));ok('  „Przelicz wszystkie” tylko przy zmienionych',g.locator('.ing [data-act=scale]:visible').count()==2)
    g.locator('[data-qi="0"]').scroll_into_view_if_needed();g.screenshot(path=O+'/ed_%d.png'%w);c.close()
  # porcje: pole w istniejącym przepisie
  c,g=nowa();otworz(g);ok('pole porcji jest, przycisk przeliczania ukryty',g.input_value('#sr-por')=='3' and not g.is_visible('#sr-pb'));g.fill('#sr-por','4');ok('po zmianie proponuje przeliczenie',g.is_visible('#sr-pb') and g.inner_text('#sr-pb')=='Przelicz składniki na 4 porcje',g.inner_text('#sr-pb'));g.evaluate("document.querySelector('#sheet .scrim').scrollTop=0");g.screenshot(path=O+'/ed_porcje.png')
  g.click('#sr-pb');g.wait_for_timeout(300);ok('  przelicza wszystko, „do smaku” zostaje',il(g)==['533.333','','266.667','1.333'],il(g));z=zapis(g);ok('  zapisuje porcje i składniki',z['por']==4 and z['ing'][0]['q']==533.333 and z['days']==2 and all('q0' not in q for q in z['ing']),z);c.close()
  # sama liczba porcji, bez ruszania składników
  c,g=nowa();otworz(g);g.fill('#sr-por','5');z=zapis(g);ok('sama liczba porcji: składniki bez zmian',z['por']==5 and z['ing'][0]['q']==400,z);c.close()
  # przeliczenie od składnika zmienia też porcje, a potem da się wrócić bez błędu zaokrągleń
  c,g=nowa();otworz(g);g.fill('[data-qi="0"]','700');g.click('.ing [data-act=scale]:visible');g.wait_for_timeout(300);ok('przeliczenie od składnika podnosi też porcje',g.input_value('#sr-por')=='5.5' and il(g)[2]=='350',(g.input_value('#sr-por'),il(g)));g.fill('#sr-por','3');g.click('#sr-pb');g.wait_for_timeout(300);ok('  powrót do 3 porcji daje te same ilości',il(g)==['400','','200','1'],il(g));c.close()
  c,g=nowa();otworz(g);g.fill('[data-qi="0"]','500');g.fill('#sr-por','6');g.click('#sr-pb');g.wait_for_timeout(300);ok('zmiana jednego składnika i porcji naraz: liczy od wpisanej ilości',il(g)==['1000','','400','2'],il(g));c.close()
  c,g=nowa();otworz(g);g.fill('#sr-por','4');g.fill('[data-qi="0"]','800');g.click('.ing [data-act=scale]:visible');g.wait_for_timeout(300);ok('porcje wpisane, potem przeliczenie od składnika: wpisana liczba zostaje',g.input_value('#sr-por')=='4' and g.is_visible('#sr-pb'));g.click('#sr-pb');g.wait_for_timeout(300);ok('  i liczy na 4 porcje, a nie za dużo',il(g)==['533.333','','266.667','1.333'],il(g));c.close()
  c,g=nowa();otworz(g,2.7);z=zapis(g);ok('ułamkowe porcje: zapis bez zmian ich nie zaokrągla','por' not in z,z);otworz(g);g.fill('[data-qi="0"]','440');g.click('.ing [data-act=scale]:visible');g.wait_for_timeout(300);z=zapis(g);ok('  po przeliczeniu ×1,1 zapisuje 3,3',z['por']==3.3,z);c.close()
  # nazwa: da się poprawić, pusta nie przejdzie, nieruszona się nie zapisuje
  c,g=nowa();otworz(g);ok('pole nazwy jest wypełnione',g.input_value('#sr-t')=='Kurczak z bobem');z=zapis(g);ok('  bez zmian: nazwy nie zapisuje','t' not in z,z)
  otworz(g);g.fill('#sr-t','  Kurczak z fasolą ');g.fill('#sr-por','4');g.click('#sr-pb');g.wait_for_timeout(300);ok('  nazwa nie ginie przy przeliczaniu',g.input_value('#sr-t').strip()=='Kurczak z fasolą');z=zapis(g);ok('  zapisuje nową nazwę',z.get('t')=='Kurczak z fasolą',z)
  otworz(g);g.fill('#sr-t','   ');z=zapis(g);ok('  pusta nazwa: nie zapisuje i zostaje w oknie',z is None and g.is_visible('#sr-t'),z);c.close()
  c,g=nowa();ok('CAPS ze strony na zwykły zapis',[X(g,'bezCaps(%s)'%json.dumps(t)) for t in('KANAPKA Z SEREM','Zupa PHO','BLT','ŻUREK','Sernik')]==['Kanapka z serem','Zupa PHO','BLT','Żurek','Sernik']);c.close()
  # bez zapisanych porcji i puste pole
  c,g=nowa();otworz(g,None);g.fill('#sr-por','4');ok('brak porcji w przepisie: nie ma czego przeliczać',not g.is_visible('#sr-pb'));z=zapis(g);ok('  ale liczba się zapisuje',z['por']==4,z);c.close()
  c,g=nowa();otworz(g);g.fill('#sr-por','');z=zapis(g);ok('puste pole czyści porcje',z['por'] is None and z['ing'][0]['q']==400,z);otworz(g);z=zapis(g);ok('bez zmian: porcji nie zapisuje na nowo','por' not in z,z);c.close()
  b.close()
finally:srv.terminate()
print('BAD',bad);sys.exit(1 if bad else 0)
