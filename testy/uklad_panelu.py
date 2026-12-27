# Panel w sklepie bez odkrywania: zakładki, rozwijanie pozycji, powiększanie i zwijanie, motyw z Planera, rozmiary na małym telefonie.
import os,json,base64,sys
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
bad=0;J0=open(R+'/auchan/planer-auchan.user.js').read();JS=J0.replace('var GAP=4000,REST=60000','var GAP=0,REST=2500');assert JS!=J0;SK=open(T+'/sklep.html').read()
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
SM=['p_sm','Śmietanka 30%',250,'ml',1,'1 × 250 ml',250,'nab'];MK=['p_mk','Mleczko kokosowe',800,'ml',2,'2 × puszka 400 ml',400,'sucho'];BR=['p_br','Zupełnie nieznana rzecz',1,'szt.',1,'1 szt.',1,'warz']
def kod(i,t,**k):return 'planer='+base64.urlsafe_b64encode(json.dumps({'v':1,'t':t,'w':'2026-12-28|2026-12-28T10:00','i':i,**k}).encode()).decode().rstrip('=')
MIARA='''()=>{const r=document.getElementById('planer-auchan').shadowRoot,p=r.querySelector('.p').getBoundingClientRect(),v=[...r.querySelectorAll('.p button:not(.gr),.p a')].filter(b=>b.offsetParent);return {male:v.filter(b=>{const q=b.getBoundingClientRect();return q.height<44||q.width<44}).map(b=>b.textContent),wystaje:v.filter(b=>{const q=b.getBoundingClientRect();return q.right>p.right+.5||q.left<p.left-.5}).map(b=>b.textContent),pion:[p.top>=0,p.bottom<=innerHeight],bok:r.querySelector('.b').scrollWidth<=r.querySelector('.b').clientWidth+1}}'''
with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for w,h,sch in((393,852,'light'),(320,568,'dark')):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,color_scheme=sch,service_workers='block');c.route('https://zakupy.auchan.pl/**',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=SK));g=c.new_page();g.set_default_timeout(8000);g.on('pageerror',lambda e:(g.url=='about:blank') or ok('błąd strony',False,str(e)));g.add_init_script('if(location.host==="zakupy.auchan.pl")document.addEventListener("DOMContentLoaded",()=>{'+JS+'\n})')
    Q=lambda s:g.locator('#planer-auchan '+s);tx=lambda:Q('.p').inner_text();kos=lambda:json.loads(g.evaluate("sessionStorage.b||'{}'"));got=lambda:(g.wait_for_selector('#planer-auchan >> text=Zobacz koszyk',timeout=90000),g.wait_for_timeout(300));tab=lambda:Q('.sg [aria-selected=true]').inner_text()
    def m(n):z=g.evaluate(MIARA);ok('  %d %s: przyciski 44 px, nic nie wystaje'%(w,n),not z['male'] and not z['wystaje'] and all(z['pion']) and z['bok'],z)
    def lista(i,t,**k):g.goto('about:blank');g.goto('https://zakupy.auchan.pl/#'+kod(i,t,**k));g.wait_for_timeout(300)
    lista([SM,MK,BR],'1');m('start');Q('[data-a=auto]').click();got();ok('%d brak na liście: otwiera „Do sprawdzenia”'%w,tab().startswith('Do sprawdzenia') and 'Zupełnie nieznana' in tx() and 'Pewne trafienia' not in tx(),tx());m('do sprawdzenia');g.screenshot(path=O+'/up_1_%d.png'%w)
    Q('[data-a=tab][data-i="1"]').click();ok('  „Gotowe”: pewne trafienia bez przycisków','Pewne trafienia (2)' in tx() and Q('.pane:not([hidden]) [data-a=swap]').first.is_hidden() and 'nieznana' not in tx(),tx());m('gotowe')
    r=Q('li:has-text("Śmietanka 30%") [data-a=row]');r.click();ok('  dotknięcie rozwija jedną pozycję',Q('li:has-text("Śmietanka 30%") [data-a=swap]').is_visible() and Q('li:has-text("Mleczko") [data-a=swap]').is_hidden() and r.get_attribute('aria-expanded')=='true');m('rozwinięta');g.screenshot(path=O+'/up_2_%d.png'%w)
    r.click();ok('  drugie dotknięcie zwija',Q('li:has-text("Śmietanka 30%") [data-a=swap]').is_hidden());r.click()
    Q('li:has-text("Śmietanka 30%") [data-a=swap]').click();Q('[data-a=pick][data-i="00522523"]').wait_for(timeout=20000);g.wait_for_timeout(300);m('zamiana');Q('[data-a=pick][data-i="00522523"]').click();got();ok('  zamiana z „Gotowe” wraca do „Gotowe” i pyta o zapamiętanie',tab().startswith('Gotowe') and Q('.e [data-a=mem]').count()==2 and kos().get('00522523')==2 and '00606871' not in kos(),(tab(),kos()));m('pytanie')
    Q('li:has-text("Śmietanka 30%") [data-a=del]').click();g.wait_for_selector('#planer-auchan >> text=Usunięte z koszyka',timeout=30000);ok('  kosz działa z rozwiniętej pozycji','00522523' not in kos(),kos())
    Q('[data-a=tab][data-i="2"]').click();ok('  „Taniej” ma przycisk szukania',Q('[data-a=scan]').is_visible() or 'Nie widzę tańszej' in tx(),tx());m('taniej')
    if Q('[data-a=scan]').count():Q('[data-a=scan]').click();got();ok('  po szukaniu tańszych zostaje „Taniej”',tab().startswith('Taniej'),tab())
    # uchwyt i gest
    H=lambda:g.evaluate("document.getElementById('planer-auchan').shadowRoot.querySelector('.p').className");ges=lambda d:g.evaluate("d=>{const e=document.getElementById('planer-auchan').shadowRoot.querySelector('.h'),t=y=>[new Touch({identifier:1,target:e,clientX:150,clientY:y})];e.dispatchEvent(new TouchEvent('touchstart',{bubbles:true,composed:true,touches:t(300),changedTouches:t(300)}));e.dispatchEvent(new TouchEvent('touchend',{bubbles:true,composed:true,cancelable:true,touches:[],changedTouches:t(300+d)}))}",d)
    Q('.gr').click(position={'x':60,'y':8});ok('  uchwyt powiększa',' big' in H());m('duży');ges(80);ok('  w dół: mniejszy',' big' not in H());ges(-80);ok('  w górę: większy',' big' in H());ges(10);ok('  drobny ruch nic nie robi',' big' in H());ges(80);ges(80);ok('  jeszcze raz w dół: zwinięty do boku',Q('.f').count()==1 and Q('.p').count()==0);Q('.f').click();ok('  otwiera się na tej samej zakładce',tab().startswith('Taniej'))
    # motyw wybrany w Planerze ważniejszy niż telefonu; bez niego jak telefon
    tlo=lambda:g.evaluate("getComputedStyle(document.getElementById('planer-auchan').shadowRoot.querySelector('.w')).getPropertyValue('--bg').trim()");inny='light' if sch=='dark' else 'dark';ok('  motyw jak w telefonie',tlo()==('#07090d' if sch=='dark' else '#e7e9ee'),tlo());lista([SM],'2',m=inny);ok('  motyw z Planera wygrywa',tlo()==('#07090d' if inny=='dark' else '#e7e9ee'),tlo())
    Q('[data-a=auto]').click();got();ok('  wszystko pewne: otwiera „Gotowe”',tab().startswith('Gotowe') and 'Śmietanka' in tx(),tx());Q('[data-a=tab][data-i="0"]').click();ok('  pusta zakładka mówi, że jest dobrze','Wszystko się zgadza' in tx());m('pusta');lista([SM],'3',m='x\"><b>');ok('  śmieci w motywie ignorowane',g.evaluate("document.getElementById('planer-auchan').shadowRoot.querySelector('.w').hasAttribute('data-t')")==False);c.close()
  b.close()
print('BAD',bad);sys.exit(1 if bad else 0)
