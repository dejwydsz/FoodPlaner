# Nazwy i ilości z linijek składników, tak jak piszą je popularne strony kulinarne.
import subprocess,time,json,sys
import os
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);bad=0
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8193','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
H=open(R+'/index.html').read().replace('var SLD=null','window.__x=function(c){return eval(c)};var SLD=null',1)
C=[["1 płaska łyżka ketchupu", "Ketchup", 1, "łyżka"], ["półtorej szklanki mąki pszennej", "Mąka pszenna", 375, None], ["Majonez Hellmann's Babuni 150 gramów", "Majonez", 150, "g"], ["3 duże filety z piersi kurczaka (około 1 kg)", "Filet z kurczaka", 1000, "g"], ["1 filet z kurczaka", "Filet z kurczaka", 200, "g"], ["Orzeszki ziemne: garść", "Orzeszki ziemne niesolone", 30, "g"], ["2 plastry sera ementaler", "Ser ementaler", 40, "g"], ["ogórki konserwowe 100 g, 2 sztuki", "Ogórki konserwowe", 100, "g"], ["1 1/2 – 1 3/4 litra bulionu warzywnego", "Bulion w kostkach", 4, "szt."], ["opcjonalnie 2 łyżki kukurydzy konserwowej", "Kukurydza z puszki", 2, "łyżka"], ["pęczek pietruszki,", "Natka pietruszki", 1, "pęcz."], ["1/2 pęczka zielonej cebulki", "Szczypiorek / dymka", 0.5, "pęcz."], ["1/2 łyżeczki bazylii", "~Bazylia suszona", 0, ""], ["1 łyżka świeżej bazylii", "~Bazylia świeża", 0, ""], ["18 cienkich plasterków boczku", "~Boczek", 0, ""], ["100 ml zimnej wody", "-", 0, ""], ["6 kostek lodu", "-", 0, ""], ["woda do gotowania kapusty 150 ml", "-", 0, ""], ["80 ml wody gazowanej", "~Woda mineralna", 0, ""]]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');c=b.new_context(viewport={'width':393,'height':1700},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block');c.add_init_script(path=T+'/atrapa.js');c.add_init_script("localStorage.tut1='1'");c.route('**/index.html',lambda r:r.fulfill(content_type='text/html; charset=utf-8',body=H));g=c.new_page();g.goto('http://127.0.0.1:8193/index.html');g.wait_for_timeout(2500)
  for raw,n,q,u in C:
   r=g.evaluate("I=>{__x('sheetRecipe(),1');window.__I=[I];return __x(\"applyFetched(S.sheet,{title:'x',found:true,ingredients:window.__I,steps:[]}),{i:S.sheet.ing.map(g=>[S.products[g.p].n,g.q,g.u]),b:S.sheet.unm.map(u=>u.slo&&u.slo.n)}\")}",raw)
   ok=(not r['i'] and not r['b']) if n=='-' else r['b']==[n[1:]] if n[0]=='~' else len(r['i'])==1 and r['i'][0][0]==n and abs(r['i'][0][1]-q)<.01 and (u is None or r['i'][0][2]==u)
   if not ok:bad+=1
   print('OK ' if ok else 'FAIL',raw,'' if ok else r)
finally:srv.terminate()

print('BAD',bad);sys.exit(1 if bad else 0)
