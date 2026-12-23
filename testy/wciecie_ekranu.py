import os
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8129','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='dark');c.add_init_script(path=T+'/atrapa.js')
  h=open(R+'/index.html').read().replace('env(safe-area-inset-top,0px)','59px').replace('env(safe-area-inset-bottom,0px)','34px')
  c.route('http://127.0.0.1:8129/',lambda r:r.fulfill(body=h,content_type='text/html; charset=utf-8'))
  g=c.new_page();g.set_default_timeout(5000);g.goto('http://127.0.0.1:8129/');g.wait_for_timeout(2600)
  B=lambda q:g.locator(q).first.bounding_box()
  def chk(n):
   g.wait_for_timeout(700);k=B('.panel');gg=B('.acct-fab');top=g.evaluate("(()=>{const r=document.querySelector('.acct-fab').getBoundingClientRect();return document.elementFromPoint(r.x+22,r.y+22).className})()")
   print(n,'panel top',round(k['y']),'bottom',round(k['y']+k['height']),'gear bottom',round(gg['y']+gg['height']),'over gear:',top,'OK' if k['y']>=gg['y']+gg['height'] and k['y']+k['height']<=852-34 else 'FAIL')
  g.click('.lg-tab[data-v=tydzien]');g.click('.cell[data-m=obiad][data-d="0"]');chk('kratka');g.screenshot(path='/tmp/s.png')
  g.click('.curd');chk('przepis');g.click('[data-act=editr]');chk('edycja');g.click('[data-act=closebtn]')
  g.wait_for_timeout(200);g.click('.acct-fab');g.wait_for_timeout(300);print('gear works after close',g.locator('#auth').count())
finally:srv.terminate()
