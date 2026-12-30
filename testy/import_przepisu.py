# Import przepisów: prawdziwe linijki składników z popularnych stron (spisane 23-24.12.2026) i opisy wklejane jako tekst.
import re,os,json,subprocess,time
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8142','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,x)
ST={'kwestiasmaku':('2',['1 łyżka oliwy','1/2 cebuli','2 ząbki czosnku','1 mały por','1 duża marchewka','1 mała puszka kukurydzy','1 litr bulionu lub rosołu','1 pojedyncza pierś kurczaka','1/4 szklanki śmietanki 30% lub mleka kokosowego','przyprawy: po 1/2 łyżeczki kminu rzymskiego, słodkiej papryki, ostrej papryki, kurkumy, suszonego oregano, mielonej kolendry oraz sól i pieprz','do podania: świeża kolendra lub natka']),
'smaker':('3-4 osoby',['500 g kurczaka (filet)','250 ml mleka kokosowego','30-40 g czerwonej lub żółtej pasty curry','150 g czerwonej papryki lub żółtej i czerwonej','2 ząbki czosnku','60 g marchewki','1 cebula, pokrojona w piórka','125 ml bulionu warzywnego lub drobiowego','60 ml oleju roślinnego lub oliwy z oliwek','sok z połowy cytryny','przyprawy: sól, pieprz, curry, płatki chili','mały kawałek imbiru (opcjonalnie) lub imbir sypany 2 g','świeża kolendra']),
'dietetykpowszechny':('2',['250g twarogu półtłustego','80g mąki','100ml mleka','2 jajka','łyżeczka proszku do pieczenia','250g borówek','6 łyżeczek słodzidła np. ksylitolu','5g oleju','100g jogurtu naturalnego'])}
IG='''🔥 Kremowy makaron z kurczakiem 🔥

Obiad w 20 minut! Zapisz na później 👇

🛒 Składniki (2 porcje):
▪️ 200 g makaronu
▪️ 300 g filetu z kurczaka
▪️ 2 ząbki czosnku
▪️ 200 ml śmietanki 30%
▪️ sól, pieprz

👩‍🍳 Przygotowanie:
1. Makaron ugotuj al dente w osolonej wodzie.
2. Kurczaka pokrój i usmaż z czosnkiem.
3. Dodaj śmietankę i wymieszaj z makaronem.

#makaron #obiad #przepis'''
IG2='''Najlepsze placki bananowe
2 banany
2 jajka
50 g mąki
Rozgnieć banany, dodaj jajka i mąkę, a potem smaż na małym ogniu.
#fit'''
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome');c=b.new_context(viewport={'width':393,'height':852},device_scale_factor=2,has_touch=True,is_mobile=True,service_workers='block',color_scheme='dark');c.add_init_script(path=T+'/atrapa.js')
  g=c.new_page();g.set_default_timeout(5000);g.on('pageerror',lambda e:ok('błąd strony',False,str(e)));odp={}
  g.route('**/functions/v1/recipe-from-url',lambda r:r.fulfill(json=odp,headers={'Access-Control-Allow-Origin':'*'}))
  g.goto('http://127.0.0.1:8142/');g.wait_for_timeout(2300);W=lambda n=300:g.wait_for_timeout(n)
  g.click('.lg-tab[data-v=baza]');W();g.evaluate("localStorage.setItem('sb-test-auth-token',JSON.stringify({access_token:'x'.repeat(30)}))")
  def nowy():
    if g.locator('#sheet .panel').count():g.click('#sheet [data-act=closebtn]');W()
    g.click('.lg-fab');W()
    if g.locator('[data-act=newr]').count():g.locator('[data-act=newr]').last.click();W()
  lst=lambda:g.evaluate("(()=>{const L=document.querySelector('#sheet .panel').innerText.split('\\n').map(x=>x.trim()).filter(Boolean),o=[];L.forEach((x,i)=>{if(x.startsWith('z przepisu: ')){const c=L[i-1].startsWith('sprawdź');o.push((c?'? ':'  ')+L[i-(c?2:1)]+'  <=  '+x.slice(12))}});return o.concat(L.filter(x=>/^Bez produktu|^Nierozpoznane/.test(x)))})()")
  OCZ={'kwestiasmaku':('2',{'1/2 cebuli':'Cebula','1 mały por':'Por','1 duża marchewka':'Marchewka','1 pojedyncza pierś kurczaka':'Filet z kurczaka','1/2 łyżeczki kurkumy':'Kurkuma mielona','sól':'Sól'},1),'smaker':('3',{'250 ml mleka kokosowego':'Mleczko kokosowe','sok z połowy cytryny':'Cytryna','świeża kolendra':'Kolendra świeża','curry':'Curry w proszku łagodne'},1),'dietetykpowszechny':('2',{'250g twarogu półtłustego':'Twaróg półtłusty','łyżeczka proszku do pieczenia':'Proszek do pieczenia','2 jajka':'Jajka','100g jogurtu naturalnego':'Jogurt naturalny'},0)}
  for n,(por,ing) in ST.items():
    nowy();odp.clear();odp.update(found=True,title='Test '+n,image='',**{'yield':por},ingredients=ing,steps=['a','b'],url='https://'+n+'.pl/x');g.fill('#sr-link','https://'+n+'.pl/x');g.click('[data-act=rfetch]');W(600);L=lst();M={x.split('  <=  ')[1]:x.split('  <=  ')[0].lstrip('? ').strip() for x in L if '  <=  ' in x};e,ex,un=OCZ[n]
    ok(n,g.input_value('#sr-por')==e and all(M.get(k)==v for k,v in ex.items()),{k:M.get(k) for k,v in ex.items() if M.get(k)!=v});ok('  nierozpoznane najwyżej '+str(un),(lambda B,N,W:B<=un and N<=2 and B+N==W)(g.locator('[data-act=runmnew]').count(),g.locator('[data-act=runmslo]').count(),int((re.search(r'Brakuje w bazie: (\d+)',g.inner_text('#toast')) or [0,0])[1])),g.inner_text('#toast'));ok('  bez malin i pomyłek','Maliny' not in M.values() and M.get('1 pojedyncza pierś kurczaka')!='Pieprz czarny mielony')
    if n=='kwestiasmaku':ok('  litr bulionu do sprawdzenia',any(x.startswith('?') and '1 litr bulionu' in x for x in L));g.screenshot(path=O+'/im1.png')
  nowy();g.click('[data-act=rsrc][data-v=tekst]');g.fill('#sr-txt',IG);W();g.screenshot(path=O+'/im2.png');g.click('[data-act=rparse]');W();ok('opis z Instagrama',g.input_value('#sr-t')=='Kremowy makaron z kurczakiem' and g.input_value('#sr-por')=='2' and 'Dodano składniki: 6' in g.inner_text('#toast'),g.inner_text('#toast'));ok('  kroki bez hasztagów i wstępu',g.input_value('#sr-note').startswith('1. Makaron ugotuj') and '#' not in g.input_value('#sr-note') and '3. Dodaj' in g.input_value('#sr-note'))
  nowy();g.click('[data-act=rsrc][data-v=tekst]');g.fill('#sr-txt',IG2);g.click('[data-act=rparse]');W();ok('opis bez nagłówków','Dodano składniki: 3' in g.inner_text('#toast') and g.input_value('#sr-note').startswith('1. Rozgnieć'))
  nowy();g.click('[data-act=rsrc][data-v=tekst]');g.fill('#sr-txt','Omlet\nSkładniki: 3 jajka\n4 porcje\nMąka: 200 g\nMleko: 1 szklanka\n500 g mięsa mielonego\n2 marchwi\nWykonanie\nWymieszaj i smaż.');g.click('[data-act=rparse]');W();L=lst();print('  ',L);J=' | '.join(L);ok('nazwa przed ilością i jedna rzecz przy nagłówku',all(x in J for x in('Jajka  <=  3 jajka','Mąka pszenna  <=  200 g Mąka','Mleko  <=  1 szklanka Mleko','Marchewka  <=  2 marchwi')) and 'porcje' not in J and 'Cynamon' not in J,J)
  nowy();g.click('[data-act=rsrc][data-v=tekst]');g.fill('#sr-txt','Hej, co słychać?');g.click('[data-act=rparse]');W();ok('tekst bez przepisu zostaje w polu','Nie widzę' in g.inner_text('#toast') and g.input_value('#sr-txt')=='Hej, co słychać?')
  b.close()
finally:srv.terminate()
print('BAD',bad)
