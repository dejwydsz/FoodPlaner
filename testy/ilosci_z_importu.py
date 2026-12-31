# Nazwy i ilości z linijek składników, tak jak piszą je popularne strony kulinarne.
import subprocess,time,json,sys
import os
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);bad=0
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8193','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)
C=[["duże jajka 2 szt.", "Jajka", 2, "szt."], ["duże ziemniaki 1 kg", "Ziemniaki", 1000, "g"], ["małe pomidorki koktajlowe 200 g", "Pomidory koktajlowe", 200, "g"], ["mięso mielone, np. wołowe - 500 g", "Mięso mielone", 500, "g"],["opc. 1/3 szklanki mleka","Mleko",83.333,"ml"],["pół kostki bulionowej","Bulion w kostkach",0.5,"szt."],["220g krewetek","Krewetki mrożone",220,"g"],["130g ryżu Arborio, do risotto","~Ryż arborio",0,""],["mała cebula, np. dymka","Cebula",1,"szt."],["1 łyżka koncentratu z pomidorów lub 3 łyżki passaty","Koncentrat pomidorowy",1,"łyżka"],["parmezan do tarcia","~Parmezan",0,""],["mąka pszenna 1 1/2 szklanki","Mąka pszenna",375,None],["cukier 1½ łyżki","Cukier",1.5,"łyżka"],["4 ziemniaki","Ziemniaki",600,"g"],["10 pieczarek","Pieczarki",200,"g"],["12–15 płatów makaronu lasagne (suche)","~Makaron lasagne",0,""],["2 mozzarelle","Mozzarella",250,"g"],["1 płaska łyżka ketchupu", "Ketchup", 1, "łyżka"], ["półtorej szklanki mąki pszennej", "Mąka pszenna", 375, None], ["Majonez Hellmann's Babuni 150 gramów", "Majonez", 150, "g"], ["3 duże filety z piersi kurczaka (około 1 kg)", "Filet z kurczaka", 1000, "g"], ["1 filet z kurczaka", "Filet z kurczaka", 200, "g"], ["Orzeszki ziemne: garść", "Orzeszki ziemne niesolone", 30, "g"], ["2 plastry sera ementaler", "Ser ementaler", 40, "g"], ["ogórki konserwowe 100 g, 2 sztuki", "Ogórki konserwowe", 100, "g"], ["1 1/2 – 1 3/4 litra bulionu warzywnego", "Bulion w kostkach", 4, "szt."], ["opcjonalnie 2 łyżki kukurydzy konserwowej", "Kukurydza z puszki", 2, "łyżka"], ["pęczek pietruszki,", "Natka pietruszki", 1, "pęcz."], ["1/2 pęczka zielonej cebulki", "Szczypiorek / dymka", 0.5, "pęcz."], ["1/2 łyżeczki bazylii", "~Bazylia suszona", 0, ""], ["1 łyżka świeżej bazylii", "~Bazylia świeża", 0, ""], ["18 cienkich plasterków boczku", "~Boczek", 0, ""], ["100 ml zimnej wody", "-", 0, ""], ["6 kostek lodu", "-", 0, ""], ["woda do gotowania kapusty 150 ml", "-", 0, ""], ["80 ml wody gazowanej", "~Woda mineralna", 0, ""]]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');c=b.new_context(viewport={'width':393,'height':1700},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("localStorage.tut1='1'");c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));g=c.new_page();g.goto('http://127.0.0.1:8193/index.html');g.wait_for_timeout(2500)
  for raw,n,q,u in C:
   r=g.evaluate("I=>{__x('sheetRecipe(),1');window.__I=[I];return __x(\"applyFetched(S.sheet,{title:'x',found:true,ingredients:window.__I,steps:[]}),{i:S.sheet.ing.map(g=>[S.products[g.p].n,g.q,g.u]),b:S.sheet.unm.map(u=>u.slo&&u.slo.n)}\")}",raw)
   ok=(not r['i'] and not r['b']) if n=='-' else r['b']==[n[1:]] if n[0]=='~' else len(r['i'])==1 and r['i'][0][0]==n and abs(r['i'][0][1]-q)<.01 and (u is None or r['i'][0][2]==u)
   if not ok:bad+=1
   print('OK ' if ok else 'FAIL',raw,'' if ok else r)
  for raw,w in (('duża marchewka, 2 ząbki czosnku',{'Marchewka':1,'Czosnek':2}),('mała cebula i ząbek czosnku',{'Cebula':1,'Czosnek':1})):
   r=g.evaluate("I=>{__x('sheetRecipe(),1');window.__I=[I];return __x(\"applyFetched(S.sheet,{title:'x',found:true,ingredients:window.__I,steps:[]}),S.sheet.ing.map(g=>[S.products[g.p].n,g.q])\")}",raw)
   if dict(map(tuple,r))!=w:bad+=1
   print('OK ' if dict(map(tuple,r))==w else 'FAIL',raw,r)
  # „Zmień” przelicza opakowanie nowego produktu, a ilość wpisaną ręcznie zostawia
  J="(function(){sheetRecipe();applyFetched(S.sheet,{title:'x',found:true,ingredients:['1 opakowanie mozzarelli'],steps:[]});var s=S.sheet,q0=s.ing[0].q;if(%s)s.ing[0].q=%s;s.chg=0;chgTo(s,Object.keys(S.products).filter(k=>S.products[k].n==='Mięso mielone')[0]);return [q0,s.ing[0].q,S.products[s.ing[0].p].pk]})()"
  a=g.evaluate("c=>__x(c)",J%('0','0'));b2=g.evaluate("c=>__x(c)",J%('1','333'))
  for n,k in(('zmiana: opakowanie nowego produktu',a[1]==a[2]),('zmiana: ręczna ilość zostaje',b2[1]==333)):
   if not k:bad+=1
   print('OK ' if k else 'FAIL',n,'' if k else (a,b2))
  # zapis, zanim zdjęcie się wczyta
  wis=[];g.route('https://wolne.test/**',lambda r:wis.append(r))
  u=g.evaluate("c=>__x(c)","(function(){sheetRecipe();applyFetched(S.sheet,{title:'Szybki zapis',found:true,url:'https://wolne.test/p',images:['https://wolne.test/a.jpg'],ingredients:['1 jajko'],steps:['a']});saveRecipe();return Object.values(S.recipes).filter(r=>r.t==='Szybki zapis').map(r=>r.photo)})()")
  if u!=['https://wolne.test/a.jpg']:bad+=1
  print('OK ' if u==['https://wolne.test/a.jpg'] else 'FAIL','szybki zapis nie gubi zdjęcia',u)
  g.wait_for_timeout(300)
  for x in wis:x.abort()
finally:srv.terminate()

print('BAD',bad);sys.exit(1 if bad else 0)
