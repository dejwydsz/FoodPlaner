# Cofnięcie tygodnia: po losowaniu, po „Nowy tydzień”, po wygenerowaniu listy; dopiski i odhaczenia zostają.
import os,json,subprocess,time
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8148','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def start():
    c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='dark');c.add_init_script(path=T+'/atrapa.js');g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8148/');g.wait_for_timeout(2300);g.click('.lg-tab[data-v=tydzien]');g.wait_for_timeout(400);return g
  srvp=lambda g:g.evaluate("__srv('plan/current')");W=lambda g,n=600:g.wait_for_timeout(n)
  tyg=lambda x:(x['slots'],[(q['r'],q.get('m')) for q in x['picks']],[q['r'] for q in x['lk']],x['lat'],x['start']);last=lambda g:{k:v.get('last') for k,v in g.evaluate("__srv('catalog/recipes').items").items()}
  g=start();p0=srvp(g);t0=tyg(p0);l0=last(g);ok('na starcie nie ma czego cofać',g.locator('[data-act=weekback]').count()==0)
  for _ in range(3):g.click('[data-act=propose]');W(g)
  t1=tyg(srvp(g));ok('trzy losowania: przycisk jest, lista jeszcze stara',g.locator('[data-act=weekback]').count()==1 and t1[0]!=t0[0] and t1[2]==t0[2]);g.screenshot(path=O+'/cof1.png')
  g.click('[data-act=genlist]');W(g,300);g.click('[data-act=genlist]');W(g);ok('lista z nowego planu',tyg(srvp(g))[2]!=t0[2] or tyg(srvp(g))[3]!=t0[3])
  g.evaluate("__inny('plan/current',{extras:{nowe:{n:'Baterie',q:'1'}},state:{p_czosnek:'got'}})");W(g)
  g.click('[data-act=weekback]');W(g);x=srvp(g);ok('po trzech losowaniach i liście wraca pierwszy tydzień',tyg(x)==t0,(tyg(x),t0));ok('  dopisane i odhaczone zostaje',x['extras'].get('nowe',{}).get('n')=='Baterie' and x['state'].get('p_czosnek')=='got',x['extras'])
  z={k:(l0[k],v) for k,v in last(g).items() if (v or None)!=(l0[k] or None)};ok('  daty „ostatnio gotowane” jak przedtem',not z,z);ok('  pasek: lista zgodna z planem','zgodna z planem' in g.inner_text('body'))
  g.click('#toast [data-act=undo]');W(g);ok('  „Cofnij” oddaje nowy tydzień',tyg(srvp(g))[0]==t1[0],tyg(srvp(g)))
  g.click('[data-act=weekback]');W(g);ok('  i jeszcze raz poprzedni',tyg(srvp(g))==t0)
  g=start();t0=tyg(srvp(g));g.click('.acts [data-act=newweek]');W(g,250);g.click('.acts [data-act=newweek]');W(g);ok('„Nowy tydzień” czyści',srvp(g)['picks']==[]);g.reload();W(g,2300);g.click('.lg-tab[data-v=tydzien]');W(g);g.click('[data-act=weekback]');W(g);ok('  po ponownym otwarciu aplikacji da się cofnąć',tyg(srvp(g))==t0,tyg(srvp(g)))
  g=start();t0=tyg(srvp(g));g.click('[data-act=propose]');W(g);g.click('#toast [data-act=undo]');W(g);ok('„Cofnij” zaraz po losowaniu',tyg(srvp(g))==t0)
  g=start();g.click('[data-act=propose]');W(g);g.evaluate("localStorage.off='1'");g.evaluate("window.dispatchEvent(new Event('offline'))");W(g,300);t1=tyg(srvp(g));g.evaluate("Object.defineProperty(navigator,'onLine',{value:false,configurable:true})");g.click('[data-act=weekback]');W(g);ok('bez internetu nic nie rusza i mówi dlaczego',tyg(srvp(g))==t1 and 'internet' in g.inner_text('#toast'),g.inner_text('#toast'))
  b.close()
finally:srv.terminate()
print('BAD',bad)
