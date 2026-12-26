# Poradnik zakupów w Auchan: otwiera się z arkusza, ma zrzuty, mieści się na małym telefonie; ogólny poradnik bez zmian.
import os,subprocess,sys,time
from playwright.sync_api import sync_playwright
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);bad=0
def ok(n,v,i=''):
  global bad;print('ok ' if v else 'BAD',n,i);bad+=0 if v else 1
srv=subprocess.Popen(['python3','-I','-m','http.server','8157','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for w,h,th in((393,852,'light'),(320,568,'dark'),(375,667,'light')):
    c=b.new_context(viewport={'width':w,'height':h},has_touch=True,is_mobile=True,service_workers='block',color_scheme=th)
    c.add_init_script(path=T+'/atrapa.js');c.add_init_script("localStorage['planer.auchan']='1';localStorage['planer.auwer']='99.0.0';localStorage.tut1='1'")
    c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));g=c.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)));g.goto('http://127.0.0.1:8157/index.html');g.wait_for_timeout(2000)
    g.evaluate('__x("sheetAuchan()")');g.wait_for_timeout(500);g.click('[data-act=autut]');g.wait_for_timeout(700)
    ok('%d arkusz zamknięty, poradnik otwarty'%w,g.locator('#tut').count()==1 and g.locator('#sheet .panel').count()==0)
    ok('%d 5 plansz'%w,g.locator('#tut .tt-s').count()==5)
    for k in range(5):
      g.wait_for_timeout(600);m=g.evaluate("""k=>{const s=document.querySelectorAll('#tut .tt-s')[k],i=s.querySelector('img'),p=s.querySelector('p').getBoundingClientRect(),b=document.querySelector('#tut .tt-bot').getBoundingClientRect(),r=i.getBoundingClientRect();return{img:i.naturalWidth,h:r.height,l:p.left,r:p.right,over:p.bottom-b.top,t:document.querySelector('.tt-next').textContent}}""",k)
      ok('%d plansza %d'%(w,k+1),m['img']==540 and m['h']>120 and m['l']>=0 and m['r']<=w and m['over']<=1 and m['t']==('Gotowe' if k==4 else 'Dalej'),m)
      g.click('.tt-next')
    g.wait_for_timeout(200);ok('%d zamknięty, strona się przewija'%w,g.locator('#tut').count()==0 and not g.evaluate("document.documentElement.classList.contains('lg-lock')"))
    g.evaluate('PlanerTut()');g.wait_for_timeout(300);ok('%d ogólny poradnik ma 6 plansz'%w,g.locator('#tut .tt-s').count()==6 and 'Ustawieniach' in g.locator('#tut .tt-s').last.inner_text())
    ok('%d bez błędów'%w,not er,er[:2]);c.close()
  b.close()
finally:srv.terminate()
print('BAD',bad);sys.exit(1 if bad else 0)
