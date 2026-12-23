import os
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
import subprocess,time,json,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8127','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
import base64
b64=lambda o:base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip('=')
exp=int(time.time())+3600;u={'id':'u1','aud':'authenticated','email':'a@b.pl'}
tok={'access_token':b64({'alg':'HS256'})+'.'+b64({'sub':'u1','exp':exp})+'.eA','refresh_token':'r','token_type':'bearer','expires_in':3600,'expires_at':exp,'user':u}
D={'catalog/products':[{'items':{'mleko':{'n':'Mleko','c':'nab','u':'ml','pk':1000,'pkl':'karton 1 l'}}},1],'catalog/recipes':[{'items':{'ows':{'t':'Owsianka','meal':'sniadanie','days':2,'ing':[{'p':'mleko','q':500}]}}},1],'plan/current':[{'picks':[{'r':'ows','m':1}],'lk':[{'r':'ows','m':1}],'state':{},'extras':{}},1]}
def mg(a,b):
  a=dict(a) if isinstance(a,dict) else {}
  for k,v in b.items():a[k]=mg(a.get(k),v) if isinstance(v,dict) else v
  return a
off=[False];members=[2]
anon=[False]
def h(r):
  q=r.request;url=q.url
  if off[0]:return r.abort()
  C={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
  if q.method=='OPTIONS':return r.fulfill(status=200,headers=C)
  A=q.headers.get('authorization','');an=('eA' not in A[-3:]) or anon[0]
  J=lambda o,s=200:r.fulfill(status=s,headers=C,content_type='application/json',body=json.dumps(o))
  if '/auth/v1/token' in url:return J({'code':'refresh_token_not_found','message':'Invalid Refresh Token'},400)
  if an and '/rest/v1/docs' in url:return J([])
  if an and 'rpc/' in url:return J({'code':'P0001','message':'brak'},400)
  if '/rest/v1/members' in url:
    n=members[0]
    if 'limit=1' in url:n=min(n,1)
    return J([{'household_id':'h1'}]*n)
  if '/rest/v1/docs' in url:
    from urllib.parse import unquote
    p=unquote(url).split('path=eq.')[1].split('&')[0]
    return J([{'path':p,'data':D[p][0],'version':D[p][1]}] if p in D else [])
  if 'rpc/doc_update' in url:
    b=json.loads(q.post_data);p=b['p'];o=D.get(p,[{},0]);D[p]=[mg(o[0],b['patch']),o[1]+1];return J(D[p][1])
  if '/auth/v1/user' in url:return J(u)
  return J({'message':'x'},404)
bad=0
def ok(n,c,x=''):
  global bad;bad+=not c;print('OK ' if c else 'FAIL',n,x)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
  def ctx(house=True):
   c=b.new_context(viewport={'width':390,'height':844},service_workers='block',has_touch=True,is_mobile=True)
   c.add_init_script("if(!localStorage.i){localStorage.i=1;localStorage.tut1='1';%slocalStorage['sb-mgbmguvydnixqnicboup-auth-token']=%s}"%("localStorage['planer.household']='h1';" if house else '',json.dumps(json.dumps(tok))))
   c.route('https://mgbmguvydnixqnicboup.supabase.co/**',h);g=c.new_page();g.set_default_timeout(4000);g.on('pageerror',lambda e:print('pageerror',str(e)[:150]));return g
  go=lambda g:(g.goto('http://127.0.0.1:8127/'),g.wait_for_timeout(2500))
  A=lambda g:g.inner_text('#auth').replace('\n',' ')[:80] if g.locator('#auth').count() else ''

  members[0]=2;Q="Object.keys(localStorage).filter(k=>k.startsWith('planer.q')).length"
  g=ctx();go(g);ok('start',g.locator('text=Mleko').count()>0)
  # sesja uniewazniona na serwerze: token wygasl, odswiezenie odrzucone
  off[0]=True;g.click('.cb >> nth=0');g.wait_for_timeout(200)
  g.evaluate("""()=>{const k='sb-mgbmguvydnixqnicboup-auth-token',t=JSON.parse(localStorage[k]);t.expires_at=1;localStorage[k]=JSON.stringify(t)}""")
  off[0]=False;g.evaluate("dispatchEvent(new Event('online'))");g.wait_for_timeout(5000)
  c=g.evaluate("localStorage['planer.c.h1.catalog/products']||''");ok('sesja padla: kopia cala','Mleko' in c,c[:40]);ok('  kolejka cala',g.evaluate(Q)==1,g.evaluate(Q));ok('  prosi o logowanie','Logowanie' in A(g),A(g))
  # plan offline
  g=ctx();go(g);g.click('.lg-tab[data-v=tydzien]');off[0]=True;n0=D['plan/current'][1]
  E1="""async()=>{const db=await claude.use('db');try{await db.doc('plan/current').update({slots:'{}',picks:[]});return 'ok'}catch(e){return e.message}}"""
  r1=g.evaluate(E1);g.wait_for_timeout(1500);print('   1:',r1,'| toast:',g.inner_text('#toast'),'| q',g.evaluate(Q));r2=g.evaluate(E1);ok('drugi raz odmowa','internet' in r2,r2)
  off[0]=False;g.evaluate("dispatchEvent(new Event('online'))");g.wait_for_timeout(1500);ok('plan na serwerze nietkniety',D['plan/current'][1]==n0 and D['plan/current'][0]['picks']!=[])
  ok('po powrocie dziala',g.evaluate(E1)=='ok');g.wait_for_timeout(700);ok('  zapisane',D['plan/current'][0]['picks']==[])
  # plan czekajacy za odhaczeniem na slabym zasiegu nie moze wyjsc pozniej
  D['plan/current'][0]['picks']=[{'r':'ows','m':1}];D['plan/current'][1]+=1;g=ctx();go(g);off[0]=True
  g.evaluate("claude.use('db').then(d=>{const x=d.doc('plan/current');x.update({state:{p_mleko:'got'}});x.update({slots:'{}',picks:[]})})");g.wait_for_timeout(1200);ok('za odhaczeniem: plan usuniety, odhaczenie zostaje',g.evaluate(Q)==1,g.evaluate(Q))
  off[0]=False;g.wait_for_timeout(7000);ok('  samo dosyla odhaczenie, plan caly',D['plan/current'][0]['picks']!=[] and D['plan/current'][0]['state'].get('p_mleko')=='got' and g.evaluate(Q)==0)
  off[0]=True;g.evaluate("claude.use('db').then(d=>d.doc('plan/current').update({picks:[]}))");g.wait_for_timeout(1000);ok('  plakietka offline',g.locator('.lg-net').is_visible());off[0]=False;g.wait_for_timeout(9500);ok('  sama znika po powrocie sieci',not g.locator('.lg-net').is_visible())
  # pelna pamiec
  g.evaluate("""()=>{let s='x'.repeat(200000),i=0;try{for(;;)localStorage['f'+i++]=s}catch(e){}s='x'.repeat(100);try{for(;;)localStorage['f'+i++]=s}catch(e){}}""")
  off[0]=True;g.evaluate("claude.use('db').then(d=>d.doc('plan/current').update({state:{p_mleko:'got'}}))");g.wait_for_timeout(500);ok('pelna pamiec: zmiana zapisana',g.evaluate(Q)==1,g.inner_text('#toast'))
  b.close()
finally:srv.terminate()
print('BAD',bad)
