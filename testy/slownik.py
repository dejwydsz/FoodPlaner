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
  g.click('[data-act=rsrc][data-v=tekst]');g.fill('#sr-txt','Sałatka z bobem\nSkładniki\n300 g bobu\n1 awokado\n50 g startego parmezanu\n200 g topinamburu\nPrzygotowanie\nWymieszaj wszystko w misce.');g.click('[data-act=rparse]');W();x=g.inner_text('#sheet .panel');ok('karta nowych produktów','Brakuje w bazie: 4' in x and 'Dodaj wszystkie (3)' in x and 'Warzywa i owoce' in x,x[:500]);g.locator('#sheet .panel').locator('text=Brakuje w bazie: 4').scroll_into_view_if_needed();g.screenshot(path=O+'/sl1.png')
  g.click('[data-act=runmall]');W();P=X("Object.values(S.products).filter(p=>!p.del)");B=[q for q in P if q['n']=='Bób'];ok('Bób założony z działem i opakowaniem',len(B)==1 and B[0]['c']=='warz' and B[0]['u']=='g' and B[0]['pk']==500,B);ok('  składniki w przepisie, nieznany czeka',X("S.sheet.ing.length")==3 and X("S.sheet.unm.length")==1 and X("S.sheet.ing.some(g=>g.q===300)"),X("JSON.stringify([S.sheet.ing,S.sheet.unm])"))
  g.click('#sheet [data-act=closebtn]');W()
  # duble i łączenie: ilości, warianty, dopiski, status, cykl, cofanie, podwójne dotknięcie
  X("prod('dub1',{n:'Ryż biały',c:'inne',u:'g',pk:400,pkl:'opak. 400 g'});prod('dub2',{n:'Ryż',c:'sucho',u:'g',pk:1000,pkl:'opak.',cycle:{on:true,every:14,packs:1,last:null}});recp('tst',{t:'Testowy',meal:'obiad',days:1,ing:[{p:'dub1',q:200},{p:'dub2',q:100},{p:'dub2',q:2,u:'łyżka'}]});recp('tst2',{t:'Drugi',meal:'obiad',days:1,ing:[{p:'dub1',q:50}]});recp('tst3',{t:'Wariant',meal:'obiad',days:1,ing:[{p:'dub2',q:3,u:'łyżka'}],alt:[{id:'w',n:'bez ryżu',minus:{dub2:3},add:[]}]});plan({extras:{dop:{p:'dub2',xq:'500',n:'Ryż'}},state:{p_dub1:'got'},lk:[{r:'tst2',m:1},{r:'tst3',m:1,alt:{w:true}}],picks:[]});1");W(900)
  st=lambda:X("JSON.stringify([S.recipes.tst.ing,S.recipes.tst3.alt,S.plan.extras.dop,S.plan.state.p_dub1,S.products.dub1.cycle&&S.products.dub1.cycle.on||false])");poz=lambda k:X("(compute().filter(i=>i.key==='p_"+k+"')[0]||{})")
  L=X("tidy().dup.map(a=>a.join('+'))");ok('dubel znaleziony',any('dub1' in a and 'dub2' in a for a in L),L);prz=st();n0=poz('dub1').get('needN',0)+poz('dub2').get('needN',0)
  X("mergeP('dub1','dub2');mergeP('dub1','dub2');1");W(900);I=X("S.recipes.tst.ing");ok('połączone: gramy zsumowane, łyżki osobno',I==[{'p':'dub1','q':300},{'p':'dub1','q':2,'u':'łyżka'}] and X("S.products.dub2.del")==True,I)
  ok('  wariant nadal usuwa składnik, dopisek zachowany',X("S.recipes.tst3.alt[0].minus.dub1")==3 and poz('dub1').get('srcs')==['Drugi','ręcznie'] and poz('dub1').get('xqty')==500 and poz('dub1').get('calcN')==900,(poz('dub1'),n0));ok('  brakujące wraca do kupienia, cykl przeszedł',poz('dub1').get('status')=='buy' and X("S.products.dub1.cycle.on")==True,poz('dub1'))
  g.click('#toast [data-act=undo]');W(900);ok('  cofnij przywraca wszystko mimo podwójnego dotknięcia',st()==prz and not X("S.products.dub2.del"),(st(),prz))
  X("prod('sz1',{n:'Cukinia',c:'warz',u:'szt.',pk:1,pkl:'szt.'});prod('sz2',{n:'Cukinie',c:'warz',u:'g',pk:500,pkl:'opak.'});recp('tst4',{t:'Cuk',meal:'obiad',days:1,ing:[{p:'sz1',q:2},{p:'sz2',q:300}]});1");W(700);ok('różne jednostki: nie łączy',X("canMerge('sz1','sz2')||canMerge('sz2','sz1')||mergeP('sz1','sz2')")==False and X("S.recipes.tst4.ing.length")==2)
  X("prod('fl',{n:'Kasza jaglana',c:'sucho',u:'szt.',pk:1,flat:true});prod('fg',{n:'Kasza jaglana',c:'sucho',u:'g',pk:400});recp('tst5',{t:'Kasza',meal:'obiad',days:1,ing:[{p:'fg',q:100}]});1");W(700);ok('produkt „bez liczenia” przyjmuje gramy',X("canMerge('fl','fg')")==True)
  # status po łączeniu: „mam w domu” nie połyka zakupów, kupione nie wraca
  for n,sa,naA,sb,cel in(('A w domu, B do kupienia','have',1,'buy','buy'),('A nie ma na liście, B kupione',None,0,'got','got'),('oba kupione','got',1,'got','got'),('A do kupienia, B kupione','buy',1,'got','buy')):
    X("prod('sta',{n:'Kasza bulgur',c:'sucho',u:'g',pk:400,del:false});prod('stb',{n:'Bulgur',c:'sucho',u:'g',pk:400,del:false});recp('ra',{t:'Ra',meal:'obiad',days:1,ing:[{p:'sta',q:200}]});recp('rb',{t:'Rb',meal:'obiad',days:1,ing:[{p:'stb',q:300}]});plan({lk:["+("{r:'ra',m:1}," if naA else "")+"{r:'rb',m:1}],picks:[],state:{p_sta:"+json.dumps(sa)+",p_stb:"+json.dumps(sb)+"}});1");W(500)
    X("mergeP('sta','stb');1");W(500);z=poz('sta').get('status');ok('status: '+n+' = '+cel,z==cel,poz('sta'))
  # własny produkt z marką w nazwie nie robi dubla
  X("prod('dawt',{n:'Passata pomidorowa Dawtona',c:'konw',u:'g',pk:700});Object.keys(S.products).filter(k=>k!=='dawt'&&/passata/i.test(S.products[k].n)).forEach(k=>prod(k,{del:true}));1");W(700);ok('własna passata z marką rozpoznana',X("findProd(parseIng('500 ml passaty pomidorowej'))")=='dawt',X("findProd(parseIng('500 ml passaty pomidorowej'))"))
  for a,b2,v in(('Mąka pszenna','Mąka żytnia',False),('Śmietanka 30%','Śmietanka 36%',False),('Filet z kurczaka','Kurczak',False),('Ziemniaki','Ziemniak',True)):ok(f'„{a}” i „{b2}” '+('to dubel' if v else 'to nie dubel'),X(f"!!(slo('{a}')&&slo('{b2}')&&slo('{a}').e===slo('{b2}').e&&sameish('{a}','{b2}'))")==v)
  X("['sz1','sz2','fl','fg'].forEach(k=>prod(k,{del:true}));1");W(700)
  g.locator('button:has-text("Produkty"):visible').first.click();W();ok('przycisk porządków','Porządki w bazie' in g.inner_text('body'));g.click('[data-act=tidy]');W();x=g.inner_text('#sheet .panel');ok('arkusz porządków','Połącz' in x and 'Ryż' in x,x[:300]);g.screenshot(path=O+'/sl2.png')
  g.locator('[data-act=tnodup]').first.click();W(800);ok('„to różne produkty” znika na stałe','dub2' not in str(X("tidy().dup")) or 'dub1' not in str(X("tidy().dup")),X("tidy().dup"))
  b.close()
finally:srv.terminate()
print('BAD',bad)
