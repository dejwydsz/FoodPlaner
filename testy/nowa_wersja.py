# Powiadomienie o nowej wersji skryptu Auchan: w Planerze (raz, dla starszych skryptów) i w panelu na stronie sklepu.
import os,json,subprocess,time,base64,re
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8152','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
JS=open(R+'/auchan/planer-auchan.user.js').read();SK=open(T+'/sklep.html').read();H=open(R+'/index.html').read()
wer=re.search(r'@version +(\S+)',JS).group(1);ok('Planer zna tę samą wersję co skrypt',"v:'"+wer+"',code" in H,wer)
kod=lambda s=None:'planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':'1','i':[['p_mleko','Mleko',1000,'ml',1,'1 × karton 1 l',1000,'nab']],**({'s':s} if s is not None else {})}).encode()).decode().rstrip('=')
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for w in(393,320):
    c=b.new_context(viewport={'width':w,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='dark');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("if(!localStorage.t){localStorage.t=1;localStorage['planer.auchan']='1';localStorage['planer.auwer']='0.3.8'}")
    c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H.replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)))
    g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8152/index.html');g.wait_for_timeout(2300);W=lambda n=500:g.wait_for_timeout(n)
    ok('informacja na liście',g.locator('.aunw').count()==1 and wer in g.inner_text('.aunw'));ok('  nic nie wystaje',g.evaluate("document.documentElement.scrollWidth<=innerWidth"));g.screenshot(path=O+'/nw_'+str(w)+'.png')
    u=g.get_attribute('.aunw .auup','href');ok('  link do skryptu',u.endswith('/auchan/planer-auchan.user.js'),u)
    j=g.evaluate("JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(__x('auCode()').slice(7).replace(/-/g,'+').replace(/_/g,'/')),c=>c.charCodeAt(0))))");ok('  lista niesie numer wersji',j.get('s')==wer and j['v']==1,j.get('s'))
    if w==393:g.click('.aunw .au-no')
    else:
      with c.expect_page() as np:g.click('.aunw .auup')
      np.value.close()
    W();ok('  znika po dotknięciu',g.locator('.aunw').count()==0);g.reload();W(2300);ok('  i nie wraca',g.locator('.aunw').count()==0)
    g.evaluate("w=>{if(localStorage['planer.auskrypt']!==w)localStorage['planer.auskrypt']='2026-01-01'}",wer);g.reload();W(2300);ok('  następnego dnia: '+('zamknięte na stałe' if w==393 else 'samo kliknięcie przypomina ponownie'),g.locator('.aunw').count()==(0 if w==393 else 1))
    # pasek wraca przy każdej kolejnej wersji i znika sam, gdy skrypt poda, że jest aktualny
    for op,js,ma in(('zamknięty przy starszej wersji wraca przy nowej',"localStorage['planer.auskrypt']='0.4.0'",1),('dawne zamknięcie „na zawsze” już nie obowiązuje',"localStorage['planer.auskrypt']='1'",1),('dotknięcie „Zaktualizuj” przy poprzedniej wersji dziś nie ukrywa nowej',"localStorage['planer.auskrypt']='0.4.0 '+__x('today()')",1),('dotknięcie „Zaktualizuj” przy tej wersji ukrywa do jutra',"localStorage['planer.auskrypt']='%s '+__x('today()')"%wer,0),('skrypt podał starszą wersję',"localStorage['planer.auwer']='0.3.9'",1),('skrypt podał aktualną wersję',"localStorage['planer.auwer']='%s'"%wer,0),('0.10 jest nowsze niż 0.4',"localStorage['planer.auwer']='0.10.0'",0)):
      g.evaluate("localStorage.removeItem('planer.auskrypt');localStorage.removeItem('planer.auwer');"+js);g.reload();W(2000);ok('  '+op,g.locator('.aunw').count()==ma)
    g.evaluate("localStorage.removeItem('planer.auskrypt');localStorage.removeItem('planer.auwer')");R0=lambda v:'planerwynik='+base64.urlsafe_b64encode(json.dumps({'v':1,'s':v,'r':[]}).encode()).decode().rstrip('=')
    ok('  numer przychodzi z wynikiem',g.evaluate("t=>(__x('auRead')(t),localStorage['planer.auwer'])",R0(wer))==wer and g.evaluate("t=>(__x('auRead')(t),localStorage['planer.auwer'])",R0('<b>'))==wer);c.close()
  # bez koszyka na liście: pasek tylko w Ustawieniach → Koszyk Auchan
  for w in(393,320):
    c=b.new_context(viewport={'width':w,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='light');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("if(!localStorage.t){localStorage.t=1;localStorage['planer.auuzyte']='1';localStorage['planer.auwer']='0.3.8'}");c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H.replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)));g=c.new_page();g.set_default_timeout(6000);g.goto('http://127.0.0.1:8152/index.html');g.wait_for_timeout(2300)
    a=g.locator('.aunw').count();g.evaluate("__x('sheetAuchan()')");g.wait_for_timeout(500);ok('%d bez koszyka na liście: pasek tylko w ustawieniach'%w,a==0 and g.locator('#sheet .aunw').count()==1 and 'Dodatek już zainstalowany' not in g.inner_text('#sheet'));ok('  nic nie wystaje',g.evaluate("document.querySelector('#sheet .panel').scrollWidth<=document.querySelector('#sheet .panel').clientWidth+1"));g.screenshot(path=O+'/nw_arkusz_%d.png'%w);g.click('#sheet .au-no');g.wait_for_timeout(600);ok('  „Zamknij” chowa go i zostawia arkusz',g.locator('.aunw').count()==0 and g.locator('#sheet .panel').count()==1)
    g.evaluate("localStorage.removeItem('planer.auskrypt')");g.check('#au-on',force=True);g.wait_for_timeout(500);g.evaluate("__x('render(true)')");g.wait_for_timeout(300);ok('  po dodaniu koszyka na listę pasek jest i tam',g.locator('#view .aunw').count()==1);c.close()
  c=b.new_context(viewport={'width':393,'height':852},service_workers='block');c.add_init_script(path=T+'/atrapa.js');g=c.new_page();g.goto('http://127.0.0.1:8152/index.html');g.wait_for_timeout(2300);ok('kto nie używa Auchan, nic nie widzi',g.locator('.aunw').count()==0);c.close()
  def sklep(js=JS):
    c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,service_workers='block',color_scheme='dark');c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));g=c.new_page();g.add_init_script('document.addEventListener("DOMContentLoaded",()=>{'+js+'\n})');return g
  Q=lambda g,s:g.locator('#planer-auchan '+s)
  J9=JS.replace("VER='"+wer+"'","VER='0.3.9'");assert J9.count("VER='0.3.9'")==1  # stały punkt odniesienia dla porównań
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod(wer));g.wait_for_timeout(400);ok('panel: bieżąca wersja = cisza',Q(g,'.nw').count()==0 and Q(g,'[data-a=auto]').count()==1)
  for s,jest in(('0.3.9',0),('0.3.10',1),('0.4',1),('0.3.5',0),('1.0.0',1),(None,0),('<b>9',0),('9'*50,0)):
    g=sklep(J9);g.goto('https://zakupy.auchan.pl/#'+kod(s));g.wait_for_timeout(400);ok('panel: wersja '+str(s)[:12]+(' = informacja' if jest else ' = cisza'),Q(g,'.nw').count()==jest and Q(g,'[data-a=auto]').count()==1)
  g=sklep();g.goto('https://zakupy.auchan.pl/#'+kod('9.0.0'));g.wait_for_timeout(400);g.screenshot(path=O+'/nw_panel.png');ok('  link do skryptu',Q(g,'.nw a').get_attribute('href')=='https://dejwydsz.github.io/FoodPlaner/auchan/planer-auchan.user.js')
  Q(g,'[data-a=nonew]').click();ok('„Nie teraz” chowa, lista zostaje',Q(g,'.nw').count()==0 and Q(g,'[data-a=auto]').count()==1);g.reload();g.wait_for_timeout(400);g.goto('https://zakupy.auchan.pl/#'+kod('9.0.0'));g.wait_for_timeout(400);ok('  nie wraca dla tej samej wersji',Q(g,'.nw').count()==0);g.goto('about:blank');g.goto('https://zakupy.auchan.pl/#'+kod('9.0.1'));g.wait_for_timeout(400);ok('  wraca przy następnej',Q(g,'.nw').count()==1)
  Q(g,'[data-a=auto]').click();g.wait_for_timeout(700);ok('  nie przeszkadza w trakcie dodawania',Q(g,'.nw').count()==0)
  b.close()
finally:srv.terminate()
print('BAD',bad)
