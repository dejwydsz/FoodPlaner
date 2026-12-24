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
    c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='dark');c.add_init_script(path=T+'/atrapa.js');c.route('http://127.0.0.1:8148/',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)));g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8148/');g.wait_for_timeout(2300);g.click('.lg-tab[data-v=tydzien]');g.wait_for_timeout(400);return g
  srvp=lambda g:g.evaluate("__srv('plan/current')");W=lambda g,n=600:g.wait_for_timeout(n)
  tyg=lambda x:(x['slots'],[(q['r'],q.get('m')) for q in x['picks']],[q['r'] for q in x['lk']],x['lat'],x['start']);last=lambda g:{k:v.get('last') for k,v in g.evaluate("__srv('catalog/recipes').items").items()}
  # ikonka, a gdy już znikła (dłuższy scenariusz), ta sama funkcja wprost
  cof=lambda g:g.click('[data-act=weekback]') if g.locator('[data-act=weekback]').count() else g.evaluate("__x('weekBack()')")
  g=start();p0=srvp(g);t0=tyg(p0);l0=last(g);ok('na starcie nie ma czego cofać',g.locator('[data-act=weekback]').count()==0)
  for _ in range(3):g.click('[data-act=propose]');W(g)
  
  for w in(393,375,360,320):
    g.set_viewport_size({'width':w,'height':852});W(g,200);bx=[q.bounding_box() for q in g.locator('.wka button').all()];ok(f'ikonka mieści się w jednym rzędzie przy {w} px',len(bx)==3 and max(q['y'] for q in bx)-min(q['y'] for q in bx)<12 and bx[2]['x']+bx[2]['width']<=w-8 and bx[2]['width']>=44 and g.evaluate("[...document.querySelectorAll('.wka .btn')].every(b=>b.scrollWidth<=b.clientWidth+1)"),bx);g.screenshot(path=O+f'/cof_{w}.png')
  g.set_viewport_size({'width':393,'height':852});t1=tyg(srvp(g));ok('trzy losowania: ikonka jest, lista jeszcze stara',g.locator('[data-act=weekback]').count()==1 and t1[0]!=t0[0] and t1[2]==t0[2]);g.screenshot(path=O+'/cof1.png')
  g.click('[data-act=genlist]');W(g,300);g.click('[data-act=genlist]');W(g);ok('lista z nowego planu',tyg(srvp(g))[2]!=t0[2] or tyg(srvp(g))[3]!=t0[3])
  g.evaluate("__inny('plan/current',{extras:{nowe:{n:'Baterie',q:'1'}},state:{p_czosnek:'got'}})");W(g)
  cof(g);W(g);x=srvp(g);ok('po trzech losowaniach i liście wraca pierwszy tydzień',tyg(x)==t0,(tyg(x),t0));ok('  dopisane i odhaczone zostaje',x['extras'].get('nowe',{}).get('n')=='Baterie' and x['state'].get('p_czosnek')=='got',x['extras'])
  z={k:(l0[k],v) for k,v in last(g).items() if (v or None)!=(l0[k] or None)};ok('  daty „ostatnio gotowane” jak przedtem',not z,z);ok('  pasek: lista zgodna z planem','zgodna z planem' in g.inner_text('body'))
  g.click('#toast [data-act=undo]');W(g);ok('  „Cofnij” oddaje nowy tydzień',tyg(srvp(g))[0]==t1[0],tyg(srvp(g)))
  cof(g);W(g);ok('  i jeszcze raz poprzedni',tyg(srvp(g))==t0)
  g=start();t0=tyg(srvp(g));g.click('.acts [data-act=newweek]');W(g,250);g.click('.acts [data-act=newweek]');W(g);ok('„Nowy tydzień” czyści',srvp(g)['picks']==[]);g.reload();W(g,2300);g.click('.lg-tab[data-v=tydzien]');W(g);cof(g);W(g);ok('  po ponownym otwarciu aplikacji kopia tygodnia nadal jest',tyg(srvp(g))==t0,tyg(srvp(g)))
  g=start();t0=tyg(srvp(g));g.click('[data-act=propose]');W(g);ok('ikonka jest po losowaniu',g.locator('[data-act=weekback]').count()==1);cof(g);W(g);ok('cofnięcie zaraz po losowaniu, ikonka znika',tyg(srvp(g))==t0 and g.locator('[data-act=weekback]').count()==0)
  g=start();g.click('[data-act=propose]');W(g,18000);a=g.locator('[data-act=weekback]').count();W(g,3500);ok('ikonka znika po 20 sekundach',a==1 and g.locator('[data-act=weekback]').count()==0,a)
  g=start();g.click('[data-act=propose]');W(g);g.evaluate("localStorage.off='1'");g.evaluate("window.dispatchEvent(new Event('offline'))");W(g,300);t1=tyg(srvp(g));g.evaluate("Object.defineProperty(navigator,'onLine',{value:false,configurable:true})");cof(g);W(g);ok('bez internetu nic nie rusza i mówi dlaczego',tyg(srvp(g))==t1 and 'internet' in g.inner_text('#toast'),g.inner_text('#toast'))
  # plan poprawiony po wygenerowaniu listy: wraca ten ostatni, nie sprzed dwóch tygodni
  gen=lambda g:(g.click('[data-act=genlist]'),W(g,300),g.locator('[data-act=genlist]').count() and g.click('[data-act=genlist]'),W(g))
  for jak in('propose','newweek'):
    g=start();g.click('[data-act=propose]');W(g);gen(g);pk=srvp(g)['picks'];pk[0]['m']=3;g.evaluate("p=>__inny('plan/current',{picks:p})",pk);W(g);tB=tyg(srvp(g));g.click('.acts [data-act='+jak+']');W(g,250)
    if jak=='newweek':g.click('.acts [data-act=newweek]');W(g)
    W(g);cof(g);W(g);ok('po poprawce porcji i „'+jak+'” wraca ostatni tydzień',tyg(srvp(g))==tB,(tyg(srvp(g)),tB))
  g=start();g.click('[data-act=propose]');W(g);cof(g);W(g);pk=srvp(g)['picks'];pk[0]['m']=3;g.evaluate("p=>__inny('plan/current',{picks:p})",pk);W(g);tA=tyg(srvp(g));g.click('[data-act=propose]');W(g);cof(g);W(g);ok('cofnięty i poprawiony tydzień nie ginie przy kolejnym losowaniu',tyg(srvp(g))==tA,(tyg(srvp(g)),tA))
  # powrót do nowego tygodnia nie przenosi starych odhaczeń ani dopisków
  g=start();g.evaluate("__inny('plan/current',{extras:{stara:{n:'Stara rzecz'}},state:{p_czosnek:'got',p_cebula:'got'}})");W(g);g.click('.acts [data-act=newweek]');W(g,250);g.click('.acts [data-act=newweek]');W(g);g.click('[data-act=propose]');W(g);gen(g);g.evaluate("__inny('plan/current',{extras:{nowa:{n:'Nowa rzecz'}},state:{p_jajka:'got'}})");W(g)
  cof(g);W(g);x=srvp(g);ok('cofnięcie po „Nowy tydzień”: stare odhaczenia wracają, nowe zostają',x['state'].get('p_czosnek')=='got' and x['state'].get('p_jajka')=='got' and not x['extras']['stara'].get('del'),x['state'])
  cof(g);W(g);x=srvp(g);ok('  powrót: bez starych odhaczeń i dopisków',not x['state'].get('p_czosnek') and x['state'].get('p_jajka')=='got' and x['extras']['stara'].get('del') and not x['extras']['nowa'].get('del'),(x['state'],x['extras']))
  cof(g);W(g);x=srvp(g);ok('  i jeszcze raz stary, w całości',x['state'].get('p_czosnek')=='got' and not x['extras']['stara'].get('del'),(x['state'],x['extras']))
  b.close()
finally:srv.terminate()
print('BAD',bad)
