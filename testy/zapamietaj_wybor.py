# Ręczny wybór działa na jedne zakupy; na stałe dopiero po potwierdzeniu: „Zawsze najpierw” albo „Gdy zabraknie”. Suszone zioła: jedno dodatkowe wyszukiwanie i propozycja.
import os,json,base64,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
bad=0;J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;import panel;JS=panel.odkryj(JS);SK=open(T+'/sklep.html').read()
def pod(a,b):
  global SK
  assert SK.count(a)==1,a;SK=SK.replace(a,b)
# kolendra: świeżej brak, w zwykłych wynikach tylko ziarna; liście pokazują się dopiero po „suszona”
pod("const n=s=>","P.push(['00831078','Kolendra Auchan sztuka','5,49','21,96 zł/kg',1],['00016827','Kolendra cała Prymat 15 g','1,68','112,00 zł/kg'],['00555501','Kolendra liście suszone Kotányi 9 g','4,99','554,44 zł/kg']);const n=s=>")
pod("L0=r;main","if(!n(q).includes('suszon'))for(let i=r.length;i--;)if(r[i][0]==='00555501')r.splice(i,1);L0=r;main")
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
SM=['p_sm','Śmietanka 30%',250,'ml',1,'1 × 250 ml',250,'nab'];MK=['p_mk','Mleczko kokosowe',800,'ml',2,'2 × puszka 400 ml',400,'sucho'];KO=['p_kol','Kolendra świeża',2,'pęcz.',2,'2 × pęczek',1,'warz']
def kod(i,t):return 'planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':t,'w':'2026-12-28|2026-12-28T10:00','i':i}).encode()).decode().rstrip('=')
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for w,h,tryb in((393,852,'light'),(320,568,'dark')):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,color_scheme=tryb,service_workers='block');c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));g=c.new_page();g.set_default_timeout(9000);g.on('pageerror',lambda e:(g.url=='about:blank') or ok('błąd strony',False,str(e)));g.add_init_script('if(location.host==="zakupy.auchan.pl")document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})')
    Q=lambda s:g.locator('#planer-auchan '+s);kos=lambda:json.loads(g.evaluate("sessionStorage.b||'{}'"));tx=lambda:Q('.p').inner_text();W=lambda:json.loads(g.evaluate("localStorage['planer.wybory']||'{}'"))
    got=lambda:(g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000),g.wait_for_timeout(300));otworz=lambda:g.evaluate("document.getElementById('planer-auchan').shadowRoot.querySelectorAll('details').forEach(d=>d.open=true)")
    def lista(i,t):g.goto('about:blank');g.goto('https://zakupy.auchan.pl/#'+kod(i,t));g.wait_for_timeout(300);Q('[data-a=auto]').click();got()
    def zamien(id):otworz();Q('li:has-text("Śmietanka 30%") [data-a=swap]').first.click();Q('[data-a=pick][data-i="%s"]'%id).wait_for(timeout=20000);Q('[data-a=pick][data-i="%s"]'%id).click();got()
    lista([SM,MK,KO],'1');k0=kos();ok('%d automat: bez pytań o zapamiętanie'%w,Q('[data-a=mem]').count()==0 and Q('[data-a=zap]').count()==0 and W()=={});x=tx();ok('  kolendra: propozycja suszonych liści, nie ziaren','Propozycja: Kolendra liście suszone' in x and 'suszone zamiast świeżych' in x and '00555501' not in k0,x[:600])
    ok('  nie ma „Skopiuj wynik”',Q('[data-a=clip]').count()==0 and Q('[data-a=rep]').count()==1)
    Q('[data-j=p]').click();got();ok('  „Weź propozycję” dodaje jedno opakowanie i nie pyta o stały wybór',kos().get('00555501')==1 and W()=={} and Q('.e [data-a=mem]').count()==0,kos())
    zamien('00522523');x=tx();ok('  po ręcznym wyborze pyta, a sam nic nie zapisuje','Wybrane na te zakupy' in x and Q('.e [data-a=mem]').count()==2 and W()=={},(x[:400],W()))
    z=g.evaluate("()=>{const r=document.getElementById('planer-auchan').shadowRoot;return [...r.querySelectorAll('[data-a=mem]')].filter(b=>b.offsetParent).map(b=>{const q=b.getBoundingClientRect();return [q.height,q.right<=innerWidth]}).concat([[44,[...r.querySelectorAll('li')].every(l=>l.scrollWidth<=l.clientWidth+1)]])}");ok('  przyciski 44 px, nic nie wystaje',all(a[0]>=44 and a[1] for a in z),z);g.screenshot(path=O+'/mem_%d.png'%w)
    g.evaluate("sessionStorage.b='{}'");lista([SM],'2');ok('  następne zakupy: automat szuka od nowa',kos()==({'00606871':1}),kos())
    zamien('00522523');Q('.e [data-a=mem][data-j="1"]').click();ok('  „Zawsze najpierw” zapisuje i potwierdza',W().get('p_sm',{}).get('id')=='00522523' and 'Zapamiętane' in tx() and Q('.e [data-a=mem]').count()==0,W());otworz();ok('  przy pozycji jest „Stały wybór” i „Zapomnij”','Stały wybór' in tx() and Q('[data-a=zap]').count()==1)
    g.evaluate("sessionStorage.b='{}'");lista([SM],'3');ok('  następne zakupy: bierze zapamiętany',list(kos())==['00522523'],kos());otworz();ok('  i widać, że to stały wybór',Q('[data-a=zap]').count()==1,tx()[:500]);g.screenshot(path=O+'/mem_staly_%d.png'%w)
    Q('[data-a=zap]').click();ok('  „Zapomnij” kasuje, koszyk bez zmian',W()=={} and list(kos())==['00522523'] and 'Zapomniane' in tx(),(W(),tx()[:300]));otworz();ok('  można zapamiętać z powrotem',Q('li [data-a=mem]').count()==2)
    ZP=lambda:json.loads(g.evaluate("localStorage['planer.zapas']||'{}'"));brak=lambda n:g.evaluate("n=>n?sessionStorage.brakuje=n:delete sessionStorage.brakuje",n)
    # druga kolejność: najpierw zwykłe szukanie, zamiennik dopiero przy braku
    g.evaluate("sessionStorage.b='{}'");lista([SM],'4');zamien('00522523');Q('.e [data-a=mem][data-j="2"]').click();ok('  „Gdy zabraknie” zapisuje tylko zamiennik',ZP().get('p_sm',{}).get('id')=='00522523' and W()=={},(ZP(),W()))
    g.evaluate("sessionStorage.b='{}'");lista([SM],'5');otworz();ok('  pierwszy wybór jest: zamiennik nieruszony, widać go przy pozycji',kos()=={'00606871':1} and 'Gdy zabraknie: Śmietanka kremowa' in tx(),(kos(),tx()[:500]))
    g.evaluate("sessionStorage.b='{}';localStorage['planer.wybory']=JSON.stringify({p_sm:{id:'00606871',n:'Śmietanka UHT 30% Łaciata 250 ml'}})");brak('laciata');lista([SM],'6');ok('  zapamiętanego pierwszego brak: automat bierze zamiennik i mówi o tym',list(kos())==['00522523'] and 'Twój zamiennik' in tx(),(kos(),tx()[:500]))
    g.evaluate("sessionStorage.b='{}'");brak('smietank');lista([SM],'7');ok('  brak obu: nic na siłę',kos()=={},kos());brak('');otworz();Q('[data-a=zap][data-j="3"]').click();ok('  „Zapomnij zamiennik” kasuje tylko zamiennik',ZP()=={} and 'p_sm' in W(),(ZP(),W()))
    # suszona kolendra zapamiętana z propozycji: następnym razem wchodzi sama, jedna sztuka
    g.evaluate("sessionStorage.b='{}'");lista([KO],'8');Q('[data-j=p]').click();got();otworz();ok('  po propozycji można ją zapamiętać tylko jako zamiennik',Q('li [data-a=mem]').count()==1 and Q('li [data-a=mem][data-j="2"]').count()==1);Q('li [data-a=mem]').click();g.evaluate("sessionStorage.b='{}'");lista([KO],'9');ok('  następne zakupy: suszona sama, jedno opakowanie',kos()=={'00555501':1},kos());otworz();g.screenshot(path=O+'/mem_zapas_%d.png'%w);z=g.evaluate("()=>[...document.getElementById('planer-auchan').shadowRoot.querySelectorAll('li')].every(l=>l.scrollWidth<=l.clientWidth+1)");ok('  nic nie wystaje',z)
    # w wynikach same wyprzedane sztuki (ziaren też nie ma): propozycja i zamiennik mają działać tak samo
    g.evaluate("sessionStorage.b='{}';sessionStorage.brakuje='kolendra cala';delete localStorage['planer.zapas']");lista([KO],'10');ok('  same wyprzedane: propozycja suszonych jest, nic nie wchodzi samo','Propozycja: Kolendra liście suszone' in tx() and kos()=={},(tx()[:400],kos()));s0=g.evaluate('window.szukano');ok('  bez zbędnych powtórek wyszukiwania',s0<=3,s0)
    g.evaluate("localStorage['planer.zapas']=JSON.stringify({p_kol:{id:'00555501',n:'Kolendra liście suszone Kotányi 9 g',q:'kolendra suszona'}})");lista([KO],'11');ok('  same wyprzedane: zapamiętany zamiennik wchodzi',kos()=={'00555501':1},kos())
    g.evaluate("sessionStorage.b='{}';localStorage['planer.zapas']='{}';localStorage['planer.wybory']=JSON.stringify({p_kol:{id:'00555501',n:'Kolendra liście suszone Kotányi 9 g',q:'kolendra suszona'}})");lista([KO],'12');ok('  suszone jako „Zawsze najpierw”: jedno opakowanie na dwa pęczki',kos()=={'00555501':1},kos())
    g.evaluate("sessionStorage.b='{}'");lista([['p_kol','Kolendra świeża',30,'g',1,'1 × 30 g',30,'warz']],'13');ok('  potrzeba w gramach: też jedno opakowanie suszonych',kos()=={'00555501':1},kos());brak('');c.close()
  b.close()
print('BAD',bad);sys.exit(1 if bad else 0)
