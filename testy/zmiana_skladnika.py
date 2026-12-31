# Przepis ze strony northcoast.pl (zgłoszenie z 31.12): marki w składnikach, „Czy to ten produkt?”, zmiana na inny z bazy albo nowy, zdjęcie z kilku kandydatów.
import subprocess,time,os,sys,struct,zlib
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8166','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1);bad=0
def png(w,h):
  c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d));return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+c(b'IDAT',zlib.compress((b'\0'+b'\x80'*w)*h))+c(b'IEND',b'')
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
I=["200 g płatów makaronu lasagne Agnesi,","150 g sera Parmigiano Reggiano.","500 ml mleka,","½ łyżeczki soli,","2 ząbki czosnku ,","1 cebula,","100 g sera Tralala,","5 g zielonego dziwactwa","sól, pieprz, oregano, tymianek."]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  for w,h in((393,852),(320,568)):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("localStorage.tut1='1'");c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));REF=[]
    def zdj(r):
      REF.append(r.request.headers.get('referer'));u=r.request.url
      if 'brak' in u:return r.fulfill(status=404,body='')
      r.fulfill(content_type='image/png',body=png(150,150) if 'mini' in u else png(800,600))
    c.route('https://zdj.test/**',zdj);g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8166/index.html');g.wait_for_timeout(2300)
    X=lambda s:g.evaluate('c=>{const r=__x(c);return r===undefined||r&&r.nodeType?1:r}',s);W=lambda n=350:g.wait_for_timeout(n);ing=lambda:X("S.sheet.ing.map(g=>({n:S.products[g.p].n,q:g.q,u:g.u,chk:g.chk||0,o:g.o||''}))");szer=lambda:g.evaluate("(()=>{const p=document.querySelector('#sheet .panel');return p.scrollWidth<=p.clientWidth+1})()")
    def dodaj(im):
      X('(closeSheet(),sheetRecipe(),1)');g.evaluate("j=>{window.__J=j}",{'title':'Lasagne','found':True,'url':'https://zdj.test/p','yield':'4','ingredients':I,'steps':['Zrób.'],**im});X('(applyFetched(S.sheet,window.__J),1)');W(600)
    dodaj({'image':'https://zdj.test/mini.png','images':['https://zdj.test/brak.png','https://zdj.test/mini.png','https://zdj.test/duze.png']});ok('%d zdjęcie: pomija brakujące i miniaturę'%w,X('S.sheet.photo')=='https://zdj.test/duze.png' and g.locator('#sr-phb img').count()==1,X('S.sheet.photo'));ok('  bez adresu strony odsyłającej',REF and not any(REF),REF)
    u=X('S.sheet.unm.map(u=>[u.name,u.slo&&u.slo.n])');ok('  marki nie mylą: lasagne i parmezan ze słownika',['Makaron lasagne','Parmezan']==[x[1] for x in u][:2],u);ok('  nic zgubionego',len(ing())+len(u)>=10,(len(ing()),u))
    s0=[x for x in ing() if 'Tralala' in x['o']];ok('  niepewny ser: pyta',len(s0)==1 and s0[0]['chk']==1,ing());ok('  szerokość',szer())
    k=[x['o'] for x in ing()].index(s0[0]['o']) if s0 else 0;g.locator('[data-act=rchg][data-i="%d"]'%k).evaluate('e=>e.scrollIntoView({block:"center"})');g.screenshot(path=O+'/zs_pyta_%d.png'%w);g.click('[data-act=rchok][data-i="%d"]'%k);W();ok('  „Tak” zatwierdza',ing()[k]['chk']==0)
    g.click('[data-act=rchg][data-i="%d"]'%k);W();g.fill('#sr-chq','mozz');W();ok('  wybór: podpowiedzi i nowy produkt',g.locator('#sr-chs [data-act=rchp]').first.inner_text().startswith('Mozz') and g.locator('#sr-chs [data-act=rchnew]').count()==1);ok('  szerokość przy wyborze',szer());g.screenshot(path=O+'/zs_wybor_%d.png'%w);n0=len(ing());g.locator('#sr-chs [data-act=rchp]').first.click();W();q=ing()[k];ok('  zmieniony w tym samym miejscu, ilość została',len(ing())==n0 and q['n'].startswith('Mozz') and q['q']==100 and q['u']=='g' and 'Tralala' in q['o'],q)
    # nowy produkt z wyboru; Anuluj niczego nie gubi
    g.click('[data-act=rchg][data-i="%d"]'%k);W();g.fill('#sr-chq','ser tralala');W();g.click('#sr-chs [data-act=rchnew]');W();ok('  nowy produkt: okno z nazwą',g.input_value('#sp-n')=='Ser tralala');g.click('#sheet [data-act=closebtn]');W();ok('  anulowanie wraca do przepisu',len(ing())==n0 and ing()[k]['n'].startswith('Mozz') and g.is_visible('#sr-chq'));g.click('#sr-chs [data-act=rchnew]');W();g.click('[data-act=savep]');W();q=ing()[k];ok('  nowy produkt zastępuje, nie dubluje',len(ing())==n0 and q['n']=='Ser tralala' and q['q']==100,q)
    # nieznany składnik: Wybierz, zmiana zdania, Utwórz
    m=X('S.sheet.unm.length');i=[x[0] for x in X('S.sheet.unm.map(u=>[u.name,u.slo&&u.slo.n])')].index('zielonego dziwactwa');g.click('.card [data-act=runm][data-i="%d"]'%i);W();ok('  „Wybierz” nie gubi składnika',X('S.sheet.unm.length')==m and g.is_visible('.card #sr-chq'));g.click('#sr-chs [data-act=rchno]');W();ok('  anulowanie też nie',X('S.sheet.unm.length')==m)
    g.click('.card [data-act=runmnew][data-i="%d"]'%i);W();g.click('#sheet [data-act=closebtn]');W();ok('  „Utwórz” i Anuluj: zostaje na liście',X('S.sheet.unm.length')==m);X('(S.sheet.uch=null,drawRecipe(),1)');g.click('.card [data-act=runm][data-i="%d"]'%i);W();g.fill('#sr-chq','szpinak');W();g.locator('#sr-chs [data-act=rchp]').first.click();W();ok('  wybrany z bazy trafia do przepisu',X('S.sheet.unm.length')==m-1 and ing()[-1]['q']==5 and 'pinak' in ing()[-1]['n'],ing()[-1])
    g.click('[data-act=runmall]');W();N=[x['n'] for x in ing()];ok('  „Dodaj wszystkie”','Makaron lasagne' in N and 'Parmezan' in N and X('S.sheet.unm.length')==0,N);g.click('[data-act=saver]');W();r=[v for v in g.evaluate("__srv('catalog/recipes').items").values() if v.get('t')=='Lasagne'];ok('  zapis: zdjęcie, porcje, bez pól roboczych',len(r)==1 and r[0]['photo']=='https://zdj.test/duze.png' and r[0]['por']==4 and not any('chk' in x or 'o' in x for x in r[0]['ing']),r)
    dodaj({'image':'https://zdj.test/brak.png'});ok('  nic się nie wczytuje: brak pustej ramki',not X("S.sheet.photo||''")and g.locator('#sr-phb img').count()==0 and g.locator('#sr-photo').count()==1);c.close()
  b.close()
finally:srv.terminate()
print('BAD',bad);sys.exit(1 if bad else 0)
