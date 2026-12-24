import os
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8124','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def new():
   c=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');c.add_init_script(path=T+'/atrapa.js')
   g=c.new_page();g.on('pageerror',lambda e:ok('pageerror',False,str(e)));go(g);return g
  def go(g,w=2200):g.goto('http://127.0.0.1:8124/');g.wait_for_timeout(w)
  E=lambda g,s:g.evaluate(s)
  cnt=lambda g:g.inner_text('.lgprog b')
  qn=lambda g:E(g,"Object.keys(localStorage).filter(k=>k.startsWith('planer.q.')).length")
  st=lambda g:E(g,"Object.values(__srv('plan/current').state||{}).filter(x=>x==='got').length")
  g=new();ok('start online',cnt(g).startswith('0/'),cnt(g))
  E(g,"localStorage.lat=600");t=E(g,"()=>new Promise(r=>{const t=performance.now();document.querySelector('.cb').click();const i=setInterval(()=>{if(document.querySelector('.lgprog b').textContent[0]==='1'){clearInterval(i);r(performance.now()-t)}},2)})")
  ok('instant toggle',t<100,round(t));g.wait_for_timeout(3000);ok('sent',st(g)==1 and qn(g)==0)
  ok('no flash back',cnt(g).startswith('1/'))
  E(g,"localStorage.lat=0;localStorage.off='1'")
  for _ in range(3):g.click('.cb >> nth=0');g.wait_for_timeout(80)
  ok('offline toggles',cnt(g).startswith('4/'),cnt(g));g.wait_for_timeout(300);g.screenshot(path=O+'/n1.png');print('  pill:',g.inner_text('.lg-net'))
  E(g,"localStorage.expired=1");go(g);ok('offline restart, expired token',g.locator('#auth').count()==0 and cnt(g).startswith('4/'),cnt(g));ok('queue kept',qn(g)>=3,qn(g))
  g.screenshot(path=O+'/n2.png')
  # partner in meantime, realtime missed
  E(g,"""()=>{const id=Object.keys(__srv('plan/current').lk).length;__inny('plan/current',{extras:{inny1:{n:'Świeczki',c:'inne',pl:'s'}},state:{x_inny1:'buy'}},true)}""")
  E(g,"localStorage.off='0';dispatchEvent(new Event('online'))");g.wait_for_timeout(1200)
  ok('delivered',st(g)==4 and qn(g)==0,(st(g),qn(g)));ok('partner kept+visible',E(g,"!!__srv('plan/current').extras.inny1") and g.locator('text=Świeczki').count()==1);ok('pill hidden',not g.locator('.lg-net').is_visible())
  E(g,"__inny('plan/current',{state:{x_inny1:'got'}})");g.wait_for_timeout(300);ok('realtime in',cnt(g).startswith('5/'),cnt(g))
  # auto retry without event
  E(g,"localStorage.off='1'");g.click('.cb >> nth=0');g.wait_for_timeout(200);E(g,"localStorage.off='0'");g.wait_for_timeout(4000);ok('auto retry',st(g)==6 and qn(g)==0)
  # undo offline
  E(g,"localStorage.off='1'");n0=cnt(g);g.click('.cb >> nth=0');g.wait_for_timeout(100);g.click('.row.done .cb >> nth=0');g.wait_for_timeout(100);ok('offline undo',cnt(g)==n0)
  # new week offline refused
  g.click('.lg-tab[data-v=tydzien]');g.click('[data-act=newweek]');g.click('[data-act=newweek]');g.wait_for_timeout(300);print('  toast:',g.inner_text('#toast'));ok('newweek refused',E(g,"__srv('plan/current').picks.length")==7)
  g.wait_for_timeout(4200)
  E(g,"localStorage.off='0';dispatchEvent(new Event('online'))");g.wait_for_timeout(500)
  g.click('[data-act=newweek]');g.click('[data-act=newweek]');g.wait_for_timeout(500);ok('newweek online',E(g,"__srv('plan/current').picks.length")==0 and g.locator('text=Brak wybranych dań').count()==1)
  g.click('[data-act=propose]');g.wait_for_timeout(500);ok('propose',E(g,"__srv('plan/current').picks.length")>0)
  g.click('[data-act=genlist]');g.wait_for_timeout(400)
  # permanent rejection
  g.click('.lg-tab[data-v=lista]');E(g,"localStorage.deny='1'");c0=cnt(g);g.click('.cb >> nth=0');g.wait_for_timeout(400);ok('rejected rolls back',cnt(g)==c0 and qn(g)==0,g.inner_text('#toast'));E(g,"localStorage.deny='0'")
  # hanging network
  E(g,"localStorage.hang='1'");k=int(c0.split('/')[0]);[ (g.click('.cb >> nth=0'),g.wait_for_timeout(60)) for _ in range(3)];ok('hanging net still instant',int(cnt(g).split('/')[0])==k+3);E(g,"localStorage.hang='0'");g.wait_for_timeout(16500);ok('hang recovers',qn(g)==0)
  # quick list
  g.click('[data-act=lgseg][data-v=quick]');E(g,"localStorage.off='1'");g.fill('#qn','Znicze');g.click('[data-act=qaddgo]');g.wait_for_timeout(200);go(g);ok('quick offline persists',g.locator('text=Znicze').count()>=1)
  E(g,"localStorage.off='0'");go(g);ok('sent at next start',qn(g)==0)
  # logout
  g.wait_for_timeout(500);g.click('.acct-fab');g.wait_for_timeout(200);g.click('[data-tb=konto]');g.click('#out');g.wait_for_timeout(2000);ok('logout clears',E(g,"Object.keys(localStorage).filter(k=>k.startsWith('planer.')).length")==0 and g.locator('#em').count()==1)
  # first start offline without copy
  g=new();E(g,"Object.keys(localStorage).filter(k=>k.startsWith('planer.c')).forEach(k=>localStorage.removeItem(k));localStorage.off='1'");go(g);ok('no copy: no onboarding',g.locator('text=Utwórz').count()==0,g.inner_text('#auth').replace('\n',' | '));g.screenshot(path=O+'/n3.png')
  # removed from household
  g=new();E(g,"localStorage.kicked='1'");go(g,4000);print('  ',g.inner_text('body')[-200:].replace('\n','|'),E(g,"Object.keys(localStorage)"));ok('removed member -> onboarding',g.locator('text=Mam kod').count()>0 and E(g,"!Object.keys(localStorage).some(k=>k.startsWith('planer.c.'))"))
  # real SW, server killed
  c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);c.add_init_script(path=T+'/atrapa.js');g=c.new_page();go(g,3000);go(g);srv.terminate();srv.wait();E(g,"localStorage.off='1'");go(g);ok('SW: app opens w/o server',cnt(g).startswith('0/'))
  b.close()
finally: srv.terminate()
print('BAD',bad)
