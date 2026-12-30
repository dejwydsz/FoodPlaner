# Teksty dla obcej osoby: składniki opcjonalne są na liście z etykietą, nic nie znika po cichu przy zapisie, Auchan zaczyna od instalacji, żadnego żargonu na ekranach.
import subprocess,time,re,os,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8163','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def ctx(w=393,h=852,ls=''):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("localStorage.tut1='1';"+ls);c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8163/index.html');g.wait_for_timeout(2300);return c,g
  X=lambda g,s:g.evaluate('c=>{const r=__x(c);return r===undefined||r&&r.nodeType?1:r}',s)
  # składniki opcjonalne: zawsze na liście, bez przycisku; etykieta tylko, gdy to dodatek do jednego dania
  for w,h in((393,852),(320,568)):
    c,g=ctx(w,h)
    X(g,"(()=>{const k=S.plan.picks[0].r,k2=S.plan.picks[1].r,I=k=>S.recipes[k].ing;['a','b','c'].forEach(x=>prod('opc'+x,{n:'Opcja '+x,c:'inne',u:'g',pk:100,pkl:'opak. 100 g'}));const G=(p,o)=>Object.assign({p:p,q:10,u:'g'},o);upd('catalog/recipes',{items:{[k]:{ing:I(k).concat([G('opca',{sug:true}),G('opcb',{sug:true}),G('opcc',{sug:true})])},[k2]:{ing:I(k2).concat([G('opcb',{sug:true}),G('opcc')])}}});const pk=S.plan.picks.slice();pk[0]=Object.assign({},pk[0],{sug:false});plan({picks:pk});S.tab='tydzien';S.wseg='porcje';render(true)})()");g.wait_for_timeout(400)
    ok('%d opcjonalne: bez przycisku w planie'%w,g.locator('[data-act=sugtog]').count()==0 and 'Dokup też' not in g.inner_text('#view'));X(g,"(S.tab='lista',render(true),1)");g.wait_for_timeout(400);W=lambda n:(lambda l:(l.count(),'opcjonalne' in l.first.inner_text() if l.count() else None))(g.locator('#view li',has_text=n))
    ok('  jedno danie: na liście z etykietą',W('Opcja a')==(1,True),W('Opcja a'));ok('  dwa dania: bez etykiety',W('Opcja b')==(1,False),W('Opcja b'));ok('  gdzie indziej potrzebne: bez etykiety',W('Opcja c')==(1,False),W('Opcja c'));ok('  nic nie wystaje',g.evaluate('document.documentElement.scrollWidth<=innerWidth'));g.locator('#view li',has_text='Opcja a').scroll_into_view_if_needed();g.screenshot(path=O+'/jt_opc_%d.png'%w);c.close()
  c,g=ctx();X(g,'sheetRecipe()');g.wait_for_timeout(400);g.click('[data-act=rsrc][data-v=tekst]');g.fill('#sr-txt','Zupa z dyni\nSkładniki:\n1 kg dyni\n2 cebule\ngarść jarmużu\nPrzygotowanie:\nUgotuj wszystko razem.');g.click('[data-act=rparse]');g.wait_for_timeout(400);t=g.inner_text('#toast');ok('po rozpoznaniu mówi, co zrobić','Dodano składniki: 1' in t and 'Brakuje w bazie: 2' in t,t)
  n0=X(g,'Object.keys(S.recipes).length');g.click('[data-act=saver]');g.wait_for_timeout(300);t=g.inner_text('#toast');ok('zapis nie gubi składników po cichu','Zapisać bez nich?' in t and X(g,'Object.keys(S.recipes).length')==n0,t);g.click('[data-act=saver]');g.wait_for_timeout(500);ok('  drugie dotknięcie zapisuje',X(g,'Object.keys(S.recipes).length')==n0+1)
  X(g,'sheetRecipe(S.plan.picks[0].r)');g.wait_for_timeout(300);g.locator('[data-qi]').first.fill('');g.click('[data-act=saver]');g.wait_for_timeout(300);t=g.inner_text('#toast');ok('pusta ilość: mówi, przy czym','Wpisz ilość przy:' in t and g.locator('.panel').count()==1,t);c.close()
  # nowy przepis: jedno źródło naraz, pola dopiero potem, jeden główny przycisk, nic wpisanego nie ginie
  for w,h in((393,852),(320,568)):
    c,g=ctx(w,h);X(g,'sheetRecipe()');g.wait_for_timeout(500);GL=lambda:g.locator('#sheet .sheetbar .pri').inner_text();pola=lambda:g.locator('#sheet input:visible,#sheet textarea:visible,#sheet select:visible').count()
    zr=lambda v:(g.click('[data-act=rsrc][data-v=%s]'%v),g.wait_for_timeout(250))
    ok('%d nowy przepis: start od linku, bez pól'%w,pola()==1 and GL()=='Pobierz' and g.locator('[data-act=rsrc]').count()==4,(pola(),GL()));g.screenshot(path=O+'/jt_nowy_link_%d.png'%w);g.fill('#sr-link','https://a.pl/x')
    zr('tekst');g.fill('#sr-txt','abc');ok('  tekst',pola()==1 and GL()=='Rozpoznaj');g.screenshot(path=O+'/jt_nowy_tekst_%d.png'%w);zr('plik');ok('  plik',pola()==0 and GL()=='Wybierz plik');g.screenshot(path=O+'/jt_nowy_plik_%d.png'%w)
    zr('form');ok('  ręcznie: pola i Zapisz',g.is_visible('#sr-t') and GL()=='Zapisz');g.fill('#sr-t','Moje danie');g.fill('#sr-por','3');g.fill('#sr-note','Krok');g.fill('#sr-d','1');g.screenshot(path=O+'/jt_nowy_form_%d.png'%w);zr('link');ok('  powrót: link i pola zostały',g.input_value('#sr-link')=='https://a.pl/x');g.fill('#sr-link','https://b.pl/y');zr('tekst');X(g,'(readRecipeForm(),1)');ok('  poprawiony link zastępuje pierwszy',X(g,'S.sheet.url')=='https://b.pl/y');ok('  tekst został',g.input_value('#sr-txt')=='abc');zr('form');ok('  pola zostały',[g.input_value(x) for x in('#sr-t','#sr-por','#sr-note','#sr-d')]==['Moje danie','3','Krok','1'])
    ok('  nic nie wystaje',g.evaluate("document.querySelector('#sheet .panel').scrollWidth<=document.querySelector('#sheet .panel').clientWidth+1"))
    zr('link');X(g,"(applyFetched(S.sheet,{title:'Ze strony',found:false,url:'https://a.pl/x'}),1)");g.wait_for_timeout(300);ok('  strona bez przepisu: sama przechodzi do tekstu',g.is_visible('#sr-txt') and 'wklej tutaj' in g.inner_text('#toast'));c.close()
  # Auchan: nowa osoba kontra ktoś ze starszą wersją
  c,g=ctx(ls="localStorage['planer.auchan']='1'");x=g.inner_text('body');ok('nowa osoba: najpierw instalacja','Najpierw instalacja' in x and 'Zaktualizuj' not in x,x[:400]);g.click('[data-act=auins]');g.wait_for_timeout(1200);ok('  „Pokaż, jak” prowadzi do kroków',0<=g.locator('#auins').bounding_box()['y']<600,g.locator('#auins').bounding_box());g.screenshot(path=O+'/jt_instalacja.png');X(g,'closeSheet()||1');g.locator('.aunw .au-no').first.click();g.wait_for_timeout(300);ok('  „Już mam” chowa',g.locator('.aunw').count()==0);c.close()
  c,g=ctx(ls="localStorage['planer.auchan']='1';localStorage['planer.auwer']='0.4.0'");x=g.inner_text('body');ok('starsza wersja: aktualizacja, nie instalacja','Zaktualizuj dodatek' in x and 'Najpierw instalacja' not in x);c.close()
  # błąd importu z pliku mówi prawdę: czeka w kolejce, brak sieci albo zły plik (wyrażenie wprost z app.js, treści błędów z warstwy danych)
  a=open(R+'/app.js').read();i=a.index('p(/czekaj. na wys/i')+2;wyr=a[i:a.index(')}},d.querySelector("#exp")',i)];g=b.new_page();E=lambda t:g.evaluate('([w,t])=>new Function("b","return "+w)({message:t})',[wyr,t])
  for t,m in(('brak połączenia, zmiany czekają na wysłanie','zapiszą się, gdy wróci'),('to wymaga internetu. Spróbuj, gdy wróci zasięg.','Spróbuj ponownie, gdy wróci'),('Load failed','Spróbuj ponownie, gdy wróci'),('Unexpected token','Wybierz plik .json')):ok('import: '+t[:30],m in E(t),E(t))
  g.close();b.close()
 # żargon, który widzieli recenzenci, nie wraca na ekrany
 zle=re.compile(r'Supabase|Confirm email|Claude|baz[ąy] danych|na szybko|propozycja dodatku|\bkratek\b|skrypt(?:u|em)? (?:Auchan|Planera)|Wczytaj wynik|gospodarstw|Kliknij')
 for f in('index.html','auchan/planer-auchan.user.js','odbior.html'):
  L=[]
  for n,l in enumerate(open(R+'/'+f).read().split('\n'),1):
    l=l.replace(r'\.\s*Kliknij/.exec','')  # wzorzec czyta napis sklepu
    l=re.sub(r'/\*.*?\*/|^\s*//.*|<!--.*?-->','',l)
    L+=['%d: %s'%(n,m.group(0)) for m in zle.finditer(l)]
  ok('bez żargonu: '+f,not L,L)
finally:srv.terminate()
# krótko: opisy pod przyciskami i w nagłówkach okien najwyżej 90 znaków (instrukcja i poradnik mogą być dłuższe)
s=open(R+'/index.html').read();s=s[:s.index('var AUS=')];L=[]
for m in re.finditer(r'<p class="(?:mt|hint|note)"[^>]*>([^<\']{91,})',s):
  if not re.search('Dodaj dowolną stronę|Robisz to raz|szuka produktów z listy',m.group(1)):L.append(m.group(1)[:120])
ok('opisy krótkie',not L,L)
print('BAD',bad);sys.exit(1 if bad else 0)
