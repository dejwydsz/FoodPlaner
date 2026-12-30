# Usuwanie przepisów i produktów: blokada, gdy są w użyciu, cofanie, trwałość i ponowne dodanie tej samej nazwy.
import subprocess,time,os,sys,json
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8164','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for w,h in((393,852),(320,568)):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("localStorage.tut1='1'");c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8164/index.html');g.wait_for_timeout(2300)
    X=lambda s:g.evaluate('c=>{const r=__x(c);return r===undefined||r&&r.nodeType?1:r}',s);W=lambda n=400:g.wait_for_timeout(n);to=lambda:g.inner_text('#toast');us=lambda s:(X('closeSheet(),%s,1'%s),W(),g.click('#sheet [data-act=%s]'%('delp' if 'Product' in s else 'delr')),W());srv_=lambda d:g.evaluate("d=>__srv(d).items",d)
    r0=X('S.plan.picks[0].r');p0=X("S.recipes['%s'].ing[0].p"%r0)
    us("sheetRecipe('%s')"%r0);ok('%d danie z planu: zablokowane'%w,'Nie można usunąć' in to() and X("!!S.recipes['%s']"%r0) and g.locator('#sheet .panel').count()==1,to())
    us("sheetProduct('%s')"%p0);ok('  produkt z przepisu: zablokowany i mówi, gdzie jest','jest w przepisie: ' in to() and X("S.recipes['%s'].t"%r0) in to() or 'jest w przepisie: ' in to() and 'i jeszcze' in to(),to());ok('  produkt został',not srv_('catalog/products')[p0].get('del'));g.screenshot(path=O+'/us_blok_%d.png'%w)
    # wariant też blokuje
    X("prod('wol1',{n:'Wolny produkt',c:'inne',u:'g',pk:100,pkl:'opak. 100 g'});prod('wol2',{n:'Tylko w wariancie',c:'inne',u:'g',pk:100,pkl:'opak. 100 g'});recp('wolny',{t:'Wolny przepis',meal:'obiad',days:1,m:1,photo:'x.png',ing:[{p:'%s',q:50}],alt:[{id:'w',n:'w',minus:{},add:[{p:'wol2',q:5}]}]});1"%p0);W()
    us("sheetProduct('wol2')");ok('  produkt z wariantu: zablokowany','Wolny przepis' in to(),to())
    us("sheetProduct('wol1')");ok('  wolny produkt: usunięty',srv_('catalog/products')['wol1'].get('del') is True and 'Usunięto: Wolny produkt' in to(),to());g.click('#toast [data-act=undo]');W();ok('  cofnięcie',srv_('catalog/products')['wol1'].get('del') is False)
    us("sheetRecipe('wolny')");ok('  wolny przepis: znika',X("!S.recipes.wolny") and srv_('catalog/recipes')['wolny'].get('del') is True and 'Usunięto: Wolny przepis' in to(),to());g.click('#toast [data-act=undo]');W();ok('  cofnięcie przywraca całość',X("!!S.recipes.wolny&&S.recipes.wolny.ing.length===1&&S.recipes.wolny.photo==='x.png'"))
    us("sheetRecipe('wolny')");us("sheetProduct('wol2')");ok('  po usunięciu przepisu produkt jest wolny',srv_('catalog/products')['wol2'].get('del') is True,to())
    X("(S.tab='baza',render(true),1)");W();ok('  nie ma go w Bazie','Wolny przepis' not in g.inner_text('#view'));ok('  ani w wyborze dania',X("(sheetAds('%s'),document.querySelector('#sheet').innerText.indexOf('Wolny przepis'))"%r0)==-1)
    # usunięte na innym telefonie, a tu zaplanowane: lista się nie kurczy; otwarta edycja nie ginie po cichu
    n0=X('compute().length');X("(closeSheet(),sheetRecipe('%s'),1)"%r0);g.evaluate("k=>__inny('catalog/recipes',{items:{[k]:{del:true}}})",r0);W();ok('  usunięte gdzie indziej: lista bez zmian',X('compute().length')==n0 and X("!S.recipes['%s']"%r0),X('compute().length'));X('(saveRecipe(),1)');W();ok('  zapis usuniętego: mówi, co się stało','został usunięty' in to(),to());g.evaluate("k=>__inny('catalog/recipes',{items:{[k]:{del:false}}})",r0);W()
    # ta sama nazwa po usunięciu: nowy przepis, bez starych danych i widoczny
    X("closeSheet(),sheetRecipe(),1");W();g.click('[data-act=rsrc][data-v=form]');g.fill('#sr-t','Wolny');X("(readRecipeForm(),S.sheet.ing.push({p:'%s',q:5,u:'g'}),drawRecipe(),1)"%p0);g.click('[data-act=saver]');W();N=[(k,v) for k,v in srv_('catalog/recipes').items() if v.get('t')=='Wolny'];ok('  ta sama nazwa ponownie: osobny, widoczny przepis',len(N)==1 and N[0][0]!='wolny' and not N[0][1].get('del') and not N[0][1].get('photo') and X("!!S.recipes['%s']"%N[0][0]),N)
    X("closeSheet(),sheetRecipe('%s'),1"%r0);W();ok('  przycisk Usuń z lewej, nic nie wystaje',g.evaluate("(()=>{const b=document.querySelector('#sheet .sheetbar'),d=b.querySelector('.dng').getBoundingClientRect(),z=b.querySelector('.pri').getBoundingClientRect();return d.right<z.left&&Math.abs(d.top-z.top)<4&&z.right<=innerWidth})()"));g.screenshot(path=O+'/us_przepis_%d.png'%w);c.close()
  # import z pliku (funkcja wprost z app.js): przywraca usunięte, ale nie to, co w pliku też jest usunięte
  a=open(R+'/app.js').read();i=a.index('async function Zs(');zs=a[i:a.index('async function Qs(',i)];g=b.new_page()
  w=g.evaluate('''async zs=>{const D={'catalog/recipes':{items:{r1:{t:'A',del:true}}},'catalog/products':{items:{a:{n:'a',del:true},b:{n:'b',del:true},c:{n:'c'}}}},U={};const r={db:{doc:p=>({get:async()=>({data:()=>D[p]}),update:async x=>{U[p]=x},set:async x=>{U[p]=x}})},use:async()=>({})};await (new Function('return '+zs)())(r,{format:'planer-export',docs:{'catalog/recipes':{items:{r1:{t:'A'},r2:{t:'B',del:true}}},'catalog/products':{items:{a:{n:'a'},b:{n:'b',del:true},c:{n:'inne'},d:{n:'d'}}}}},'add');return U}''',zs)
  I=w['catalog/recipes']['items'];P=w['catalog/products']['items'];ok('import przywraca usunięty przepis',I['r1'].get('del') is False and I['r2'].get('del') is True,I);ok('import: produkty',P.get('a')=={'del':False} and 'b' not in P and 'c' not in P and P['d']['n']=='d',P)
  b.close()
finally:srv.terminate()
print('BAD',bad);sys.exit(1 if bad else 0)
