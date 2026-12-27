# „Weź propozycję” w „Do wybrania”: bierze zamiennik dopiero po dotknięciu i nie zapamiętuje go jako stałego wyboru.
import os,json,base64,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
bad=0;J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;import panel;JS=panel.odkryj(JS);SK=open(T+'/sklep.html').read()
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
kod='planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':'1','w':'2026-12-28|2026-12-28T10:00','i':[['p_sm','Śmietanka 30%',250,'ml',1,'1 × 250 ml',250,'nab'],['p_mleczko_kok','Mleczko kokosowe',800,'ml',2,'2 × puszka 400 ml',400,'sucho'],['p_cebula','Cebula',2,'szt.',2,'2 szt.',1,'warz']]}).encode()).decode().rstrip('=')
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for w,h,tryb in((393,852,'light'),(320,568,'dark')):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,color_scheme=tryb,service_workers='block');c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));g=c.new_page();g.set_default_timeout(9000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.add_init_script('document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})')
    Q=lambda s:g.locator('#planer-auchan '+s);kos=lambda:json.loads(g.evaluate("sessionStorage.b||'{}'"));tx=lambda:Q('.p').inner_text();st=lambda:json.loads(g.evaluate("localStorage['planer.lista']"))
    g.goto('https://zakupy.auchan.pl/#'+kod);g.wait_for_timeout(300);Q('[data-a=auto]').click();g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000)
    # stan jak po szukaniu: śmietanki nie ma, jest propozycja; cebula jeszcze nie szukana
    g.evaluate("()=>{const l=JSON.parse(localStorage['planer.lista']);l.res.p_sm={s:'brak',c:9,no:[],al:[{n:'Coś innego',pr:'1,00'}],pz:{id:'00606871',n:'Śmietanka UHT 30% Łaciata 250 ml',pr:'5,68',g:1,w:'zwykła zamiast innej'}};delete l.res.p_cebula;localStorage['planer.lista']=JSON.stringify(l);sessionStorage.b=JSON.stringify({'00670209':2})}");g.reload();g.wait_for_timeout(400);Q('[data-a=open]').click()
    if Q('[data-a=sum]').count():Q('[data-a=sum]').first.click()
    x=tx();ok('%d propozycja jest widoczna, koszyk bez zmian'%w,'Propozycja: Śmietanka UHT 30%' in x and 'zwykła zamiast innej' in x and kos()=={'00670209':2},x[:500])
    z=g.evaluate("()=>{const r=document.getElementById('planer-auchan').shadowRoot,b=r.querySelector('[data-j=p]').getBoundingClientRect(),s=b.top;return [b.height,b.right,innerWidth,[...r.querySelectorAll('li')].every(l=>l.scrollWidth<=l.clientWidth+1)]}");ok('  przycisk ma 44 px i nic nie wystaje',z[0]>=44 and z[1]<=z[2] and z[3],z);g.screenshot(path=O+'/zam_%d.png'%w)
    if w==393:# sklep najpierw nie potwierdza, człowiek dodaje tę samą propozycję z kart
      g.evaluate("sessionStorage.gluchy='00606871'");Q('[data-j=p]').click();g.wait_for_selector('#planer-auchan >> text=nie potwierdził dodania',timeout=60000);ok('  brak potwierdzenia: nic nie udaje',kos()=={'00670209':2},kos());g.evaluate("sessionStorage.removeItem('gluchy')");Q('[data-a=pick][data-i="00606871"]').click()
    else:Q('[data-j=p]').click()
    g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=60000);g.wait_for_timeout(300);r=st()['res'];ok('  po dotknięciu trafia do koszyka i zostaje w podsumowaniu',kos()=={'00670209':2,'00606871':1} and r['p_sm']['s']=='ok' and 'p_cebula' not in r,(kos(),r.get('p_sm')));ok('  nie staje się stałym wyborem',json.loads(g.evaluate("localStorage['planer.wybory']||'{}'"))=={});c.close()
  b.close()
print('BAD',bad);sys.exit(1 if bad else 0)
