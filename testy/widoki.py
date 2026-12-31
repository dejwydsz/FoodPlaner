import os
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8126','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
def ok(n,c,x=''):print('OK ' if c else 'FAIL',n,x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for sch in('light','dark'):
   c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme=sch);c.add_init_script(path=T+'/atrapa.js');g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('pageerror',False,str(e)))
   g.goto('http://127.0.0.1:8126/');g.wait_for_timeout(2300);s=lambda n:(g.wait_for_timeout(650),g.screenshot(path=f'{O}/{sch}-{n}.png'))
   P=lambda e:g.evaluate(e)
   n=g.inner_text('.row .nm >> nth=0');g.click('.cb >> nth=0');s('1')
   ok('toast',n in g.inner_text('#toast'));g.click('[data-act=undo]');g.wait_for_timeout(200);ok('undo',g.inner_text('.lgprog b').startswith('0/') and g.inner_text('.row .nm >> nth=0')==n)
   # wymuszony produkt cykliczny wraca po cofnięciu
   g.click('[data-act=chkmiss] >> nth=0');g.wait_for_timeout(200)
   k=P("(()=>{const i=__srv('catalog/products').items;return 'p_'+Object.keys(i).find(k=>i[k].cycle&&i[k].cycle.force)})()")
   g.click(f'.cb[data-key={k}]');g.wait_for_timeout(200);g.click('[data-act=undo]');g.wait_for_timeout(250);ok('undo forced cyclic stays',g.locator(f'.cb[data-key={k}][aria-pressed=false]').count()==1,k)
   g.click('[data-act=open] >> nth=1');g.click('[data-act=have]');g.wait_for_timeout(100);g.click('[data-act=undo]');g.wait_for_timeout(200)
   P("localStorage.off='1'");g.click('.cb >> nth=0');P("scrollTo(0,700)");g.wait_for_timeout(300);s('2');P("localStorage.off='0'")
   P("scrollTo(0,99999)");s('3');ok('tap',g.locator('.tap').first.bounding_box()['height']>=44)
   g.click('.lg-tab[data-v=tydzien]');s('4');ok('mini hidden on week',not g.locator('.lg-mini').is_visible())
   g.click('.cell.on >> nth=1');g.click('text=Zobacz przepis');s('5');t0=g.inner_text('.rvl li b >> nth=0');g.click('[data-act=rvm][data-d="1"]');ok('mult',g.inner_text('.rvl li b >> nth=0')!=t0,(t0,g.inner_text('.rvl li b >> nth=0')))
   f=g.get_attribute('.hrt2','aria-pressed');g.click('.hrt2');g.wait_for_timeout(200);ok('fav live',g.get_attribute('.hrt2','aria-pressed')!=f)
   g.click('[data-act=editr]');g.wait_for_timeout(300);g.click('[data-act=ptab][data-v=d]');g.fill('#sr-d','1');g.click('[data-act=saver]');g.wait_for_timeout(300);ok('edit saved, week stays',g.locator('.panel').count()==0 and g.locator('h1').inner_text()=='Tydzień' and P("__srv('catalog/recipes').items.tikka.days")==1)
   g.click('.lg-tab[data-v=baza]');s('6');g.fill('#rq','cebula');g.wait_for_timeout(100);ok('search ingredient',0<g.locator('.rc').count()<13,g.locator('.rc').count());g.fill('#rq','zzz');ok('none',g.locator('text=Nic nie pasuje').count()==1);g.fill('#rq','');g.click('[data-act=rfav]');ok('fav filter',g.locator('.rc').count()==g.locator('.hrt.on').count());g.click('[data-act=rfav]')
   g.click('[data-act=openr] >> nth=3');s('7');c.close()
  b.close()
finally: srv.terminate()
