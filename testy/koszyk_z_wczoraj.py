# Nowy dzień albo nowa lista, a w koszyku coś już jest: jedno wejście do koszyka, szukanie tylko reszty, bez dubli.
import os,json
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
import base64
bad=0;J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;import panel;JS=panel.odkryj(JS);SK=open(T+'/sklep.html').read()
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
kod=lambda i,t='1':'planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':t,'i':i}).encode()).decode().rstrip('=')
MK=['p_mleczko_kok','Mleczko kokosowe',800,'ml',2,'2 × puszka 400 ml',400,'sucho'];SM=['p_sm','Śmietanka 30%',250,'ml',1,'1 × 250 ml',250,'nab'];CE=['p_cebula','Cebula',2,'szt.',2,'2 szt.',1,'warz'];JA=['p_jajka','Jajka',10,'szt.',1,'1 × opak. 10 szt.',10,'nab'];ML=['p_mleko','Mleko',1000,'ml',1,'1 × karton 1 l',1000,'nab']
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def sklep(kosz,ss={}):
    c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,service_workers='block',color_scheme='dark');c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));g=c.new_page();g.on('pageerror',lambda e:'sessionStorage' in str(e) or ok('błąd strony',False,str(e)))
    g.add_init_script("if(!sessionStorage.t){sessionStorage.t=1;sessionStorage.b='"+json.dumps(kosz)+"';for(const [k,v] of Object.entries("+json.dumps(ss)+"))sessionStorage[k]=v}");g.add_init_script("document.addEventListener('DOMContentLoaded',()=>{const f=document.querySelector('form');f&&f.addEventListener('submit',()=>sessionStorage.szuk=+(sessionStorage.szuk||0)+1);"+JS+'\n})');return g
  Q=lambda g,s:g.locator('#planer-auchan '+s);kos=lambda g:json.loads(g.evaluate("sessionStorage.b||'{}'"));tx=lambda g:Q(g,'.p').inner_text();sz=lambda g:g.evaluate('+(sessionStorage.szuk||0)');wk=lambda g:g.evaluate('+(sessionStorage.wKoszyku||0)')
  got=lambda g,t=90000:(g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=t),g.wait_for_timeout(300))
  def start(kosz,lista,ss={}):
    g=sklep(kosz,ss);g.goto('https://zakupy.auchan.pl/#'+kod(lista,'dzis'));g.wait_for_timeout(400);return g
  # część listy leży w koszyku od wczoraj
  g=start({'00670209':2,'00606871':1},[MK,SM,CE]);ok('mówi, że coś już jest w koszyku','W koszyku coś już jest' in tx(g),tx(g));g.screenshot(path=O+'/kw1.png')
  g.add_init_script("document.addEventListener('DOMContentLoaded',()=>setInterval(()=>{const h=document.getElementById('planer-auchan'),m=h&&h.shadowRoot&&h.shadowRoot.querySelector('.z .m');if(!m)return;const l=JSON.parse(sessionStorage.napisy||'[]'),t=m.textContent;if(!l.some(q=>q[0]===t)){l.push([t,Math.round(m.getBoundingClientRect().height)]);sessionStorage.napisy=JSON.stringify(l)}},20))")
  Q(g,'[data-a=auto]').click();got(g);x=tx(g);nap=json.loads(g.evaluate("sessionStorage.napisy||'[]'"));i=[k for k,q in enumerate(nap) if q[0]=='W koszyku było już 2 poz. z listy']
  ok('na początku mówi, ile już było w koszyku',len(i)==1 and nap[i[0]][1]<30,nap);ok('  nigdy razem z wartością',not any('było' in q[0] and 'zł' in q[0] for q in nap),nap)
  ok('szuka tylko brakującej cebuli, bez dubli',kos(g)=={'00670209':2,'00606871':1,'00297778':1} and sz(g)==1 and wk(g)==1,(kos(g),sz(g),wk(g)));ok('  podsumowanie liczy wszystko','Dodane: 3 z 3' in x and 'było' not in x,x[:200]);g.screenshot(path=O+'/kw2.png')
  # następna lista jest nowa: sprawdza jeszcze raz i niczego nie szuka
  g.goto('about:blank');g.goto('https://zakupy.auchan.pl/#'+kod([MK,SM,CE],'jutro'));g.wait_for_timeout(400);n=sz(g);Q(g,'[data-a=auto]').click();got(g);ok('wszystko już jest: zero wyszukiwań',sz(g)==n and 'Dodane: 3 z 3' in tx(g) and kos(g)=={'00670209':2,'00606871':1,'00297778':1},(sz(g)-n,tx(g)[:150],kos(g)))
  # za mało sztuk: dobiera brakujące, nie zdejmuje i nie dubluje
  g=start({'00670209':1},[MK]);Q(g,'[data-a=auto]').click();got(g);ok('za mało w koszyku: dobiera do potrzeby',kos(g)=={'00670209':2},kos(g))
  # podobne, ale inne produkty nie udają tych z listy
  g=start({'00589250':1,'00501367':1,'00845431':1},[CE,ML]);Q(g,'[data-a=auto]').click();got(g);k=kos(g);ok('cebula czerwona i mleko kokosowe to nie cebula i mleko',k.get('00297778')==1 and k.get('00781532')==1 and k['00501367']==1,k)
  g=start({'00501367':1},[CE,['p_cc','Cebula czerwona',1,'szt.',1,'1 szt.',1,'warz']]);Q(g,'[data-a=auto]').click();got(g);ok('czerwona trafia do czerwonej',kos(g)=={'00501367':1,'00297778':1} and sz(g)==1,(kos(g),sz(g)))
  # ten sam produkt dla dwóch pozycji nie liczy się podwójnie
  g=start({'00670209':2},[MK,['p_mk2','Mleczko kokosowe',400,'ml',1,'1 × puszka 400 ml',400,'sucho']]);Q(g,'[data-a=auto]').click();got(g);ok('dwie pozycje, jeden produkt: suma się zgadza',kos(g)=={'00670209':3},kos(g))
  # długi koszyk: karty poza ekranem nie istnieją, a i tak znajduje ostatnią
  dl=['00034041','00399564','00262893','00993795','00706845','00845431','00720355','00997334','00294562','00589250','00168343','00883803','00589256','00339849','00339858','00522523','00362764','00794095','00529177','00606871'];g=start({k:1 for k in dl},[SM]);Q(g,'[data-a=auto]').click();got(g);ok('długi koszyk przejrzany do końca',sz(g)==0 and kos(g)=={k:1 for k in dl},(sz(g),kos(g)))
  # pusty koszyk: bez wchodzenia na jego stronę
  g=start({},[CE]);ok('pusty koszyk: bez dopisku','coś już jest' not in tx(g));Q(g,'[data-a=auto]').click();got(g);ok('  i bez wejścia do koszyka',wk(g)==0 and kos(g)=={'00297778':1},(wk(g),kos(g)))
  # strona koszyka nie działa: nie kręci się w kółko, tylko szuka normalnie
  g=start({'00606871':1},[CE]);g.route('https://zakupy.auchan.pl/basket',lambda r:r.fulfill(status=302,headers={'location':'https://zakupy.auchan.pl/?x=1'}));Q(g,'[data-a=auto]').click();got(g);ok('koszyk niedostępny: dokańcza bez niego',kos(g)=={'00606871':1,'00297778':1},kos(g))
  # lista zaczęta starszą wersją: sztuki przypisane do zrobionej pozycji nie liczą się drugi raz
  g=start({'00670209':2},[MK,['p_mk2','Mleczko kokosowe',400,'ml',1,'1 × puszka 400 ml',400,'sucho']]);g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.res={p_mleczko_kok:{g:2,s:'ok',id:'00670209',n:'Mleczko kokosowe Auchan 400 ml',q:2,pr:'4,99',tn:[]}};localStorage['planer.lista']=JSON.stringify(l)}");g.reload();g.wait_for_timeout(400);Q(g,'[data-a=open]').click();Q(g,'[data-a=auto]').first.click();got(g);ok('lista z poprzedniej wersji: trzecia puszka dokupiona',kos(g)=={'00670209':3},kos(g))
  # licznik koszyka pojawia się dopiero po chwili, a jeden produkt jest już niedostępny
  g=sklep({'00606871':1,'00670209':2},{'pozno':1500,'brakuje':'mleczko'});g.goto('https://zakupy.auchan.pl/#'+kod([SM,MK]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);ok('spóźniony licznik: koszyk i tak sprawdzony',wk(g)==1 and sz(g)>0 and 'niedostępne: Mleczko' in tx(g) and 'Dodane: 1 z 2' in tx(g),(wk(g),tx(g)[:200]))
  # rzeczy spoza listy widać w raporcie
  g=sklep({'00606871':1,'00845431':3});g.context.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl');g.goto('https://zakupy.auchan.pl/#'+kod([SM]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);Q(g,'[data-a=rep]').click();g.wait_for_timeout(400);y=g.evaluate('navigator.clipboard.readText()');ok('raport: co jest w koszyku poza listą','nie na liście: Mleko kokosowe House of Asia 400 ml ×3' in y and '(było w koszyku)' in y,y)
  g=sklep({'00670209':1});g.context.grant_permissions(['clipboard-read','clipboard-write'],origin='https://zakupy.auchan.pl');g.goto('https://zakupy.auchan.pl/#'+kod([MK]));g.wait_for_timeout(300);Q(g,'[data-a=auto]').click();got(g);Q(g,'[data-a=rep]').click();g.wait_for_timeout(400);y=g.evaluate('navigator.clipboard.readText()');ok('  dobrane do potrzeby nie udaje „spoza listy”','nie na liście' not in y and '×2' in y,y)
  # dopasowanie nazw: to samo co w skrypcie, na nazwach ze sklepu
  import subprocess;w=subprocess.run(['node',T+'/auchan_koszyk_test.js'],capture_output=True,text=True);print(w.stdout,end='');ok('dopasowanie koszyka',w.returncode==0,w.stderr[-400:])
  # wartość obejmuje też to, co było
  g=start({'00670209':2,'00606871':1},[MK,SM]);Q(g,'[data-a=auto]').click();got(g);ok('wartość z tym, co było','15,66 zł' in tx(g),tx(g)[:150])
  b.close()
print('BAD',bad)
