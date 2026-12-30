# Zakładki w oknach produktu, przepisu i Auchan: zmiany z każdej zakładki się zapisują, nic nie ginie przy przełączaniu ani rysowaniu na nowo; Ustawienia jako okno od dołu.
import subprocess,time,os,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8165','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def ctx(w,h,ls=''):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("localStorage.tut1='1';"+ls);c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8165/index.html');g.wait_for_timeout(2300);return c,g
  for w,h in((393,852),(320,568)):
    c,g=ctx(w,h);X=lambda s:g.evaluate('c=>{const r=__x(c);return r===undefined||r&&r.nodeType?1:r}',s);W=lambda n=350:g.wait_for_timeout(n);srv_=lambda d:g.evaluate("d=>__srv(d).items",d);zak=lambda v:(g.click('#sheet [data-act=ptab][data-v=%s]'%v),W());szer=lambda:g.evaluate("(()=>{const p=document.querySelector('#sheet .panel');return p.scrollWidth<=p.clientWidth+1})()")
    pid=X("S.recipes[S.plan.picks[0].r].ing[0].p");p0=srv_('catalog/products')[pid]
    # zapis bez zmian niczego nie psuje
    X("(sheetProduct('%s'),1)"%pid);W();g.click('[data-act=savep]');W();p1=srv_('catalog/products')[pid];ok('%d produkt: zapis bez zmian'%w,all(p1.get(k)==p0.get(k) for k in('n','c','u','pk','pkl')) and bool(p1.get('flat'))==bool(p0.get('flat')) and bool(p1.get('home'))==bool(p0.get('home')),(p0,p1))
    X("(sheetProduct('%s'),1)"%pid);W();ok('  start od podstaw',g.is_visible('#sp-c') and not g.is_visible('#sp-pk') and not g.is_visible('#sp-cyc'));g.select_option('#sp-c','inne');g.fill('#sp-sub','coś');g.check('#sp-home')
    zak('o');g.fill('#sp-pkl','worek 3 kg');g.fill('#sp-pk','3000');ok('  szerokość',szer());zak('c');ok('  pola cyklu ukryte',not g.is_visible('#sp-every') or g.is_checked('#sp-cyc'));g.check('#sp-cyc');ok('  po włączeniu widoczne',g.is_visible('#sp-every'));g.fill('#sp-every','9');g.fill('#sp-packs','2');zak('p');ok('  po powrocie wpisy są',g.input_value('#sp-sub')=='coś' and g.is_checked('#sp-home'))
    k=g.evaluate("(()=>{const s=document.querySelector('#sheet .ptabs'),k=s.querySelector('.knob').getBoundingClientRect(),o=s.querySelector('[aria-pressed=true]').getBoundingClientRect();return [k.left-o.left,k.width-o.width].map(Math.abs)})()");W(500);k=g.evaluate("(()=>{const s=document.querySelector('#sheet .ptabs'),k=s.querySelector('.knob').getBoundingClientRect(),o=s.querySelector('[aria-pressed=true]').getBoundingClientRect();return [k.left-o.left,k.width-o.width].map(Math.abs)})()");ok('  soczewka na właściwej zakładce',max(k)<2,k)
    g.click('[data-act=savep]');W();q=srv_('catalog/products')[pid];ok('  zapis z trzech zakładek',q['c']=='inne' and q['sub']=='coś' and q['home'] is True and q['pkl']=='worek 3 kg' and q['pk']==3000 and q['cycle']['on'] is True and q['cycle']['every']==9 and q['cycle']['packs']==2,q)
    # przepis
    rid=X('S.plan.picks[0].r');X("(sheetRecipe('%s'),1)"%rid);W();n0=g.locator('#sheet .ing').count();zak('d');g.fill('#sr-d','1');g.select_option('#sr-meal','kolacja');zak('k');g.click('[data-act=rnote]');W();ok('  kroki: zostaje na swojej zakładce',g.is_visible('#sr-note'));g.fill('#sr-note','Nowe kroki');zak('s');g.fill('#sr-por','7');g.fill('[data-qi="0"]','123')
    g.click('[data-act=rming][data-i="1"]');W();ok('  usunięcie składnika: zakładka i wpisy zostają',g.is_visible('#sr-ps') and g.locator('#sheet .ing').count()==n0-1 and g.input_value('#sr-por')=='7' and g.input_value('[data-qi="0"]')=='123' and g.input_value('#sr-d')=='1' and g.input_value('#sr-note')=='Nowe kroki')
    zak('d');g.click('[data-act=sfav]');W();ok('  ulubione nie zmienia zakładki',g.is_visible('#sr-d'));ok('  szerokość',szer());g.screenshot(path=O+'/zo_dane_%d.png'%w)
    zak('s');g.fill('[data-qi="0"]','');zak('d');g.click('[data-act=saver]');W();ok('  błąd w ukrytej zakładce: przechodzi do niej','Wpisz ilość przy' in g.inner_text('#toast') and g.is_visible('[data-qi="0"]'));g.fill('[data-qi="0"]','123');zak('k');g.click('[data-act=saver]');W();r=srv_('catalog/recipes')[rid];ok('  zapis z trzech zakładek',r['days']==1 and r['meal']=='kolacja' and r['note']=='Nowe kroki' and r['por']==7 and r['ing'][0]['q']==123 and len(r['ing'])==n0-1,r)
    # Auchan
    X('(sheetAuchan(),1)');W();ok('  Auchan, nowa osoba: od razu instalacja',g.is_visible('#sheet .rvs') and not g.is_visible('[data-act=auopen]'));zak('z');ok('  zakupy',g.is_visible('[data-act=auopen]') and not g.is_visible('#sheet .rvs'));g.click('#sheet [data-act=auins]');W();ok('  „Pokaż, jak” włącza instalację',g.is_visible('#sheet .rvs'));ok('  szerokość',szer());X("(closeSheet(),localStorage.setItem('planer.auwer','99.0.0'),sheetAuchan(),1)");W();ok('  z dodatkiem: od razu zakupy',g.is_visible('[data-act=auopen]'));X('(closeSheet(),1)')
    # przyciski sterujące nie mniejsze niż 40 px
    X("(S.tab='tydzien',S.wseg='porcje',render(true),1)");W();m=g.evaluate("[...document.querySelectorAll('#view .pick button,#view .lgseg button')].map(b=>[b.innerText||b.getAttribute('aria-label'),b.offsetWidth,b.offsetHeight]).filter(x=>x[2]<39||x[1]<39)");ok('  przyciski min. 40 px',not m,m[:4]);n=X('S.plan.picks.length');g.locator('[data-act=rmpick]').last.click();W();ok('  × usuwa danie z planu',X('S.plan.picks.length')==n-1);c.close()
  b.close()
finally:srv.terminate()
print('BAD',bad);sys.exit(1 if bad else 0)
