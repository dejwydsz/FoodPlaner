import os
T=os.path.dirname(os.path.abspath(__file__));R=os.path.dirname(T);O=os.environ.get('WYNIKI','/tmp')
import subprocess,time,json,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-I','-m','http.server','8128','--bind','127.0.0.1','-d',R],stderr=subprocess.DEVNULL);time.sleep(1)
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
def h(r):
  q=r.request;url=q.url
  if off[0]:return r.abort()
  C={'access-control-allow-origin':'*','access-control-allow-headers':'*','access-control-allow-methods':'*'}
  if q.method=='OPTIONS':return r.fulfill(status=200,headers=C)
  J=lambda o,s=200:r.fulfill(status=s,headers=C,content_type='application/json',body=json.dumps(o))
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
  go=lambda g:(g.goto('http://127.0.0.1:8128/'),g.wait_for_timeout(2500))
  A=lambda g:g.inner_text('#auth').replace('\n',' ')[:300] if g.locator('#auth').count() else ''
  for nm,mem,house in(('2 osoby, bez kopii',2,True),('1 osoba',1,True),('2 osoby, nowy telefon',2,False)):
   members[0]=mem;g=ctx(house);go(g);ok(nm,A(g)=='' and g.locator('text=Mleko').count()>0,A(g))
   if A(g):continue
   go(g);ok('  drugi start z kopii',A(g)=='' and g.locator('text=Mleko').count()>0)
   off[0]=True;n=len(D['plan/current'][0]['state']);g.click('.cb >> nth=0');g.wait_for_timeout(300);t=g.inner_text('.lgprog b');go(g);ok('  offline + restart',g.inner_text('.lgprog b')==t,t)
   off[0]=False;g.evaluate("dispatchEvent(new Event('online'))");g.wait_for_timeout(800);ok('  dosłane',g.evaluate("Object.keys(localStorage).filter(k=>k.startsWith('planer.q')).length")==0,D['plan/current'][0]['state'])
  members[0]=0;g=ctx();go(g);ok('0 członkostw -> dołączanie','Mam kod' in A(g),A(g))
  b.close()
finally:srv.terminate()
print('BAD',bad)
