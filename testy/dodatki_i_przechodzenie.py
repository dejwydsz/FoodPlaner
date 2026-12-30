import os
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8131','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='dark',permissions=['clipboard-read','clipboard-write']);c.add_init_script(path=T+'/atrapa.js')
  g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('pageerror',False,str(e)))
  go=lambda:(g.goto('http://127.0.0.1:8131/'),g.wait_for_timeout(2300));go();E=g.evaluate;W=lambda n=250:g.wait_for_timeout(n);S=lambda n:(W(650),g.screenshot(path=f'/tmp/ad{n}.png'))
  tab=lambda v:(g.click(f'.lg-tab[data-v={v}]'),W())
  E("__inny('catalog/recipes',{items:{naan:{t:'Chlebek naan',meal:'dodatek',days:1,m:1,por:4,ing:[{p:'maka',q:400},{p:'jogurt_grecki',q:150}]}}})");W()
  E("__inny('plan/current',{})");buy=lambda:E("document.querySelector('.lgprog b').textContent");row=lambda n:E("n=>{const r=[...document.querySelectorAll('.row')].find(r=>r.querySelector('.nm')&&r.querySelector('.nm').textContent===n);return r?r.innerText.replace(/\\n/g,' | '):null}",n)
  maka=E("__srv('catalog/products').items.maka.n");m0=row(maka);jog=E("__srv('catalog/products').items.jogurt_grecki.n");print('  przed:',m0,'//',row(jog))
  tab('tydzien');g.click('.cell[data-m=obiad][data-d="3"]');W();ok('naan nie na liście dań',g.locator('.ri[data-act=setcell][data-r=naan]').count()==0)
  g.click('[data-act=adpick]');S(1);ok('dodatki pierwsze',g.locator('ul.rl').first.locator('.rt b').first.inner_text()=='Chlebek naan');H=g.locator('.rlh').all_inner_texts();ok('kolejność działów',[x.lower() for x in H]==['dodatki','przekąski','pozostałe przepisy'],H);g.fill('#cellq','naan');W();ok('szukanie',g.locator('.ri:visible').count()==1);g.click('.ri[data-a=naan]');W();S(2)
  ok('wrócił do kratki z dodatkiem',g.locator('.adr').count()==1);P=lambda:E("__srv('plan/current')");ad=lambda k:[x.get('ad') for x in P()[k] if x['r']=='kofty'][0]
  ok('plan i lista',ad('picks')==[{'r':'naan','m':1}] and ad('lk')==[{'r':'naan','m':1}])
  g.click('.adr [data-d="1"]');W();ok('×1,25',ad('lk')[0]['m']==1.25,g.inner_text('.adr .num'));g.click('.adr [data-d="-1"]');W();g.click('[data-act=closebtn]');W()
  ok('siatka oznaczona',g.locator('.ctad').count()==2,g.locator('.ctad').first.inner_text());ok('lista zgodna',g.locator('.gen.ok').count()==1);S(3)
  tab('lista');print('  po:',row(maka),'//',row(jog));ok('składniki na liście',row(maka)!=m0 and 'naan' in row(jog).lower())
  S(4)
  # dodatek tylko z listy, bez podpowiedzi
  tab('tydzien');g.click('.cell[data-m=obiad][data-d="3"]');W();g.click('.ri[data-r=curry]');W();ok('dodatek znika z daniem',not any(x.get('ad') for x in P()['picks']))
  g.click('.cell[data-m=obiad][data-d="3"]');W();g.click('.ri[data-r=kofty]');W();ok('bez podpowiadania dodatku po wyborze dania','naan' not in g.inner_text('#toast').lower() and not ad('picks'),g.inner_text('#toast'));g.click('.cell[data-m=obiad][data-d="3"]');W();ok('w kratce tylko „+ Dodatek”',g.locator('[data-act=adadd]').count()==0 and g.locator('.chips2 button').all_inner_texts()==['+ Dodatek'],g.locator('.chips2 button').all_inner_texts());g.click('[data-act=adpick]');W();g.click('.ri[data-a=naan]');W();ok('dodane z listy',ad('picks')==[{'r':'naan','m':1}]);g.click('[data-act=closebtn]');W()
  g.click('.cell[data-m=obiad][data-d="3"]');W();g.click('[data-act=addel]');W();ok('usunięcie',ad('picks')==[] and g.locator('.adr').count()==0);g.click('[data-act=adpick]');W();g.click('.ri[data-a=naan]');W();g.click('[data-act=closebtn]')
  g.click('[data-act=wseg][data-v=porcje]');W();ok('w porcjach',g.locator('.pick .adr').count()==1);S(5);g.click('[data-act=wseg][data-v=plan]')
  # offline
  E("localStorage.off='1';dispatchEvent(new Event('offline'))");E("claude.use('db').then(d=>d.doc('lists/quick').update({x:1}))");W(400);g.click('.cell[data-m=obiad][data-d="3"]');W();g.click('[data-act=addel]');W();ok('offline odmowa',ad('picks')==[{'r':'naan','m':1}],g.inner_text('#toast'));g.click('[data-act=closebtn]');E("localStorage.off='0';dispatchEvent(new Event('online'))");W(800)
  # przechodzenie
  g.click('.acct-fab');W(500);g.click('#carry');S(6);A=lambda t,m:g.get_attribute(f'[data-act=carry][data-t={t}][data-m={m}]','aria-pressed')
  d={(t,m):A(t,m)=='true' for t in('sniadanie','obiad','kolacja','przekaska','ready') for m in('sniadanie','obiad','kolacja','przekaska')};ok('domyślne',sorted(k for k,v in d.items() if v)==sorted([('sniadanie','sniadanie'),('obiad','obiad'),('obiad','kolacja'),('kolacja','obiad'),('kolacja','kolacja'),('przekaska','przekaska'),('ready','kolacja')]))
  slots0=P()['slots'];g.click('[data-act=carry][data-t=obiad][data-m=kolacja]');W();ok('zapis',E("__srv('meta/settings')")=={'carry':{'obiad':{'kolacja':False}}} and A('obiad','kolacja')=='false');ok('tydzień nietknięty',P()['slots']==slots0)
  g.click('[data-act=closebtn]')
  def prop(chk,n=6):
    for _ in range(n):
      g.click('[data-act=propose]');W(120);sl=json.loads(P()['slots']);R=E("__srv('catalog/recipes').items")
      if any(R[v]['meal']=='dodatek' for v in sl.values()):return 'dodatek w planie'
      e=chk(sl,R)
      if e:return e
  ok('obiad nie schodzi na kolację',prop(lambda sl,R:next((k for k,v in sl.items() if k.startswith('kolacja') and R[v]['meal']=='obiad'),None)) is None)
  g.click('.acct-fab');W(500);g.click('#carry');W();g.click('[data-act=carry][data-t=obiad][data-m=obiad]');W();ok('opis bez przechodzenia',g.locator('text=Zostaje tylko w dniu').count()==1);g.click('[data-act=closebtn]')
  from collections import Counter
  ok('bez przechodzenia: danie 1 dzień i nadal proponowane',prop(lambda sl,R:next((v for v,n in Counter(sl.values()).items() if R[v]['meal']=='obiad' and n>1),None) or (None if any(R[v]['meal']=='obiad' for v in sl.values()) else 'brak obiadów')) is None)
  go();g.click('.acct-fab');W(500);g.click('#carry');W();ok('  zapamiętane',A('obiad','obiad')=='false');g.click('[data-act=carry0]');W();ok('przywróć',A('obiad','obiad')=='true' and A('obiad','kolacja')=='true');g.click('[data-act=closebtn]')
  # danie wybrane w cudzej kratce trzyma się swojego ustawienia
  E("__inny('catalog/recipes',{items:{gotob:{t:'Pierogi gotowe',meal:'obiad',ready:true,days:3,m:1,ing:[{p:'maka',q:100}]},kol3:{t:'Zapiekanka kolacyjna',meal:'kolacja',days:3,m:1,ing:[{p:'maka',q:100}]},ob3:{t:'Gulasz testowy',meal:'obiad',days:3,m:1,ing:[{p:'maka',q:100}]}}})");W()
  tab('tydzien')
  def wstaw(r,m):
    E("__inny('plan/current',{slots:'{}',picks:[]})");W();g.click(f'.cell[data-m={m}][data-d="0"]');W();g.click(f'.ri[data-act=setcell][data-r={r}]');W();return sorted(k for k,v in json.loads(P()['slots']).items() if v==r)
  ust=lambda t,o:(E("a=>__inny('meta/settings',{carry:{[a[0]]:Object.fromEntries(['sniadanie','obiad','kolacja','przekaska'].map(m=>[m,a[1].includes(m)]))}})",[t,o]),W())
  x=wstaw('gotob','obiad');ok('gotowiec obiadowy domyślnie zostaje przy obiedzie',x==['obiad_0','obiad_1','obiad_2'],x)
  for t,r,m in(('ready','gotob','obiad'),('kolacja','kol3','obiad'),('obiad','ob3','kolacja')):
    ust(t,[]);x=wstaw(r,m);ok(f'{t} bez przechodzenia, kratka {m}',x==[m+'_0'],x)
  ust('kolacja',['kolacja']);x=wstaw('kol3','obiad');ok('kolacja tylko na kolacje',x==['kolacja_1','kolacja_2','obiad_0'],x)
  g.click('.acct-fab');W(500);g.click('#carry');W();g.click('[data-act=carry0]');W();g.click('[data-act=closebtn]');W()
  x=wstaw('gotob','obiad');ok('po przywróceniu jak domyślnie',x==['obiad_0','obiad_1','obiad_2'],x)
  tab('baza');ok('sekcja Dodatki',g.locator('h2:has-text("Dodatki")').count()==1)
  g.click('[data-act=openr][data-r=naan]');W();ok('widok dodatku','Dodatek' in g.inner_text('.mealr') and 'starcza' not in g.inner_text('.rvm'));g.click('[data-act=mealopen]');W();S(7);g.click('[data-act=mealset][data-v=przekaska]');W();ok('zmiana rodzaju z widoku',E("__srv('catalog/recipes').items.naan.meal")=='przekaska' and 'Przekąska' in g.inner_text('.mealr'));g.click('[data-act=undo]');W();ok('  cofnięcie',E("__srv('catalog/recipes').items.naan.meal")=='dodatek');g.click('[data-act=editr]');W();ok('edycja typ',g.input_value('#sr-meal')=='dodatek')
  b.close()
finally:srv.terminate()
print('BAD',bad)
