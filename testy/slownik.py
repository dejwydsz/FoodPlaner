# Słownik produktów: rozpoznawanie składników, dodawanie jednym dotknięciem, duble i łączenie.
import os,json,subprocess,time
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8146','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1);bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,'' if c else x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='dark');c.add_init_script(path=T+'/atrapa.js')
  c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)))
  g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));g.goto('http://127.0.0.1:8146/index.html');g.wait_for_timeout(2300);X=lambda s:g.evaluate('c=>__x(c)',s);W=lambda n=400:g.wait_for_timeout(n)
  ok('słownik wczytany bez powtórzeń',X('sld().length')>280 and X("(()=>{const n=sld().map(e=>nrm(e.n));return n.length===new Set(n).size})()") and X("sld().every(e=>CATN[e.c]&&e.pk>0&&/^(szt\\.|g|ml|pęcz\\.|ząbków)$/.test(e.u))"),X("sld().filter(e=>!CATN[e.c]||!/^(szt\\.|g|ml|pęcz\\.|ząbków)$/.test(e.u)).map(e=>e.n)"))
  zle=X("sld().map(e=>[e.n,(slo(e.n)||{}).e]).filter(x=>!x[1]||x[1].n!==x[0]).map(x=>x[0]+' -> '+(x[1]||{}).n)");ok('każda nazwa trafia we własny wpis',not zle,zle)
  D={'300 g bobu':'Bób','garść świeżej bazylii':'Bazylia świeża','1 łyżeczka suszonego oregano':'Oregano','sok z 1 cytryny':'Cytryna','3 żółtka':'Jajka','2 piersi z kurczaka':'Filet z kurczaka','500 g mielonej wołowiny':'Mięso mielone wołowe','kasza bulgur 100 g':'Kasza bulgur','1 łyżka octu balsamicznego':'Ocet balsamiczny','250 g mrożonego szpinaku':'Szpinak mrożony','30-40 g czerwonej lub żółtej pasty curry':'Pasta curry czerwona','1/2 szklanki mleka kokosowego':'Mleczko kokosowe','1 pęczek natki pietruszki':'Natka pietruszki','2 korzenie pietruszki':'Pietruszka (korzeń)','śmietana 18% 200 g':'Śmietana 18%','100 g malin mrożonych':'Maliny mrożone','1 puszka pomidorów krojonych':'Pomidory krojone','2 łyżki sosu sojowego':'Sos sojowy','1 ząbek czosnku':'Czosnek','80 g mąki tortowej':'Mąka pszenna'}
  for k,v in D.items():
    w=X('(()=>{const s=slo(parseIng('+json.dumps(k)+').name);return s&&s.ok?s.e.n:null})()');ok(k+' = '+v,w==v,w)
  for k in('mleko kozie','jogurty dla Oli','ser owczy bryndza','mak niebieski'):ok('„'+k+'” nie udaje znanego',not X('(()=>{const s=slo('+json.dumps(k)+');return !!(s&&s.ok)})()'))
  ok('ilość po nazwie',X("(()=>{const p=parseIng('Kasza bulgur - 100 g');return p.q+p.u})()")=='100g')
  # przepis z nowymi składnikami: jedno dotknięcie
  g.click('.lg-tab[data-v=baza]');W();g.click('.lg-fab');W()
  if g.locator('[data-act=newr]').count():g.locator('[data-act=newr]').last.click();W()
  g.click('#sr-txd summary');g.fill('#sr-txt','Sałatka z bobem\nSkładniki\n300 g bobu\n1 awokado\n50 g startego parmezanu\n200 g topinamburu\nPrzygotowanie\nWymieszaj wszystko w misce.');g.click('[data-act=rparse]');W();x=g.inner_text('#sheet .panel');ok('karta nowych produktów','Nowe w Twojej bazie: 4' in x and 'Dodaj wszystkie (3)' in x and 'Warzywa i owoce' in x,x[:500]);g.locator('text=Nowe w Twojej bazie').scroll_into_view_if_needed();g.screenshot(path=O+'/sl1.png')
  g.click('[data-act=runmall]');W();P=X("Object.values(S.products).filter(p=>!p.del)");B=[q for q in P if q['n']=='Bób'];ok('Bób założony z działem i opakowaniem',len(B)==1 and B[0]['c']=='warz' and B[0]['u']=='g' and B[0]['pk']==500,B);ok('  składniki w przepisie, nieznany czeka',X("S.sheet.ing.length")==3 and X("S.sheet.unm.length")==1 and X("S.sheet.ing.some(g=>g.q===300)"),X("JSON.stringify([S.sheet.ing,S.sheet.unm])"))
  g.click('#sheet [data-act=closebtn]');W()
  # duble: różne jednostki i dwa wpisy w jednym przepisie
  X("prod('dub1',{n:'Ryż biały',c:'inne',u:'g',pk:400,pkl:'opak. 400 g'});prod('dub2',{n:'Ryż',c:'sucho',u:'szt.',pk:1,pkl:'opak.'});recp('tst',{t:'Testowy',meal:'obiad',days:1,ing:[{p:'dub1',q:200},{p:'dub2',q:1},{p:'dub2',q:100,u:'g'}]});recp('tst2',{t:'Drugi',meal:'obiad',days:1,ing:[{p:'dub1',q:50}]});1");W(700)
  L=X("tidy().dup.map(a=>a.join('+'))");ok('dubel znaleziony',any('dub1' in a and 'dub2' in a for a in L),L);prz=X("JSON.stringify(S.recipes.tst.ing)");ine=[a for a in L if 'dub1' not in a]
  X("mergeP('dub1','dub2');1");W(700);I=X("S.recipes.tst.ing");ok('połączone: jeden produkt, ilości zsumowane w gramach',len(I)==1 and I[0]['p']=='dub1' and I[0]['q']==700 and X("S.products.dub2.del")==True,I);ok('  komunikat każe sprawdzić ilość','Sprawdź ilość w: Testowy' in g.inner_text('#toast'),g.inner_text('#toast'))
  g.click('#toast [data-act=undo]');W(700);ok('  cofnij przywraca',X("JSON.stringify(S.recipes.tst.ing)")==prz and not X("S.products.dub2.del"),X("JSON.stringify(S.recipes.tst.ing)"))
  g.locator('button:has-text("Produkty"):visible').first.click();W();ok('przycisk porządków','Porządki w bazie' in g.inner_text('body'));g.click('[data-act=tidy]');W();x=g.inner_text('#sheet .panel');ok('arkusz porządków','Połącz' in x and 'Ryż' in x,x[:300]);g.screenshot(path=O+'/sl2.png')
  g.locator('[data-act=tnodup]').first.click();W(800);ok('„to różne produkty” znika na stałe','dub2' not in str(X("tidy().dup")) or 'dub1' not in str(X("tidy().dup")),X("tidy().dup"))
  b.close()
finally:srv.terminate()
print('BAD',bad)
