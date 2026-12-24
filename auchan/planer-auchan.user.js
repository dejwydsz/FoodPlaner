// ==UserScript==
// @name         Planer → koszyk Auchan
// @description  Przenosi listę zakupów z Planera do koszyka na zakupy.auchan.pl. Nie zamawia, nie płaci, nie omija zabezpieczeń.
// @version      0.3.2
// @match        https://zakupy.auchan.pl/*
// @updateURL    https://dejwydsz.github.io/FoodPlaner/auchan/planer-auchan.user.js
// @downloadURL  https://dejwydsz.github.io/FoodPlaner/auchan/planer-auchan.user.js
// @grant        none
// @run-at       document-end
// @noframes
// ==/UserScript==
(function(){
'use strict';
var old=document.getElementById('planer-auchan');if(old){old.dispatchEvent(new Event('planer-open'));return}
var KL='planer.lista',KW='planer.wybory',D={jajka:'jaja z wolnego wybiegu',filet:'filet z piersi kurczaka',ogorek:'ogórek długi',ser_zolty:'ser gouda',mleko_owsiane:'napój owsiany',fasola:'fasola czerwona',makaron_uszka:'makaron uszka',kret:'kret żel do rur'};
var ls={get:function(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
function nrm(s){return String(s||'').toLowerCase().replace(/ł/g,'l').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\s+/g,' ').trim()}
function txt(e){return e?(e.textContent||'').replace(/\s+/g,' ').trim():''}
function lab(b){return (b.getAttribute('aria-label')||txt(b)).replace(/\s+/g,' ').trim()}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function wait(ms){return new Promise(function(r){setTimeout(r,ms)})}
function until(f,ms){var t=Date.now();return new Promise(function(res){(function go(){var v=null;try{v=f()}catch(e){}if(v)return res(v);if(Date.now()-t>ms)return res(null);setTimeout(go,120)})()})}
/* lista z Planera: #planer=<base64url JSON>; [[klucz,nazwa,potrzeba,jednostka,opakowań,opis,wielkość opakowania,dział]] */
function decode(s){var m=/planer=([\w-]+)/.exec(s||'');if(!m)return null;try{var b=atob(m[1].replace(/-/g,'+').replace(/_/g,'/')),a=new Uint8Array(b.length);for(var i=0;i<b.length;i++)a[i]=b.charCodeAt(i);var j=JSON.parse(new TextDecoder().decode(a));if(!j||!Array.isArray(j.i))return null;
  return {id:String(j.t||''),i:j.i.filter(function(x){return Array.isArray(x)&&x[0]&&x[1]}).slice(0,200).map(function(x){return {k:String(x[0]),n:String(x[1]),need:+x[2]||0,u:String(x[3]||''),p:Math.min(30,Math.max(1,+x[4]||1)),l:String(x[5]||''),pk:+x[6]||0,c:String(x[7]||'')}}),at:0,res:{}}}catch(e){return null}}
var L=ls.get(KL),W=ls.get(KW)||{},V={open:false,mode:'',msg:'',cards:null,q:'',busy:false,n:0,peek:false,beat:0},run=0;
function take(s){var n=decode(s);if(!n)return false;if(!L||L.id!==n.id||!n.id){L=n;save()}V.open=true;return true}
function save(){ls.set(KL,L)}
if(take(location.hash)){try{history.replaceState(history.state,'',location.pathname+location.search)}catch(e){}}
/* ---- strona sklepu ---- */
function sbox(){return document.querySelector('[role=search],form[action*="search"]')||(document.querySelector('header input,[role=banner] input')||{}).parentElement||null}
function sinput(){var b=sbox();return b&&b.querySelector('input')}
function curQ(){return nrm(new URLSearchParams(location.search).get('q'))}
function pid(a){var m=/\/products\/(?:.*\/)?(\d{6,10})(?:[/?#]|$)/.exec(a.getAttribute('href')||'');return m&&m[1]}
function cardOf(a,id){var e=a,best=null;while((e=e.parentElement)&&e.tagName!=='MAIN'&&e!==document.body){var ids=[].map.call(e.querySelectorAll('a[href*="/products/"]'),pid);if(ids.some(function(x){return x&&x!==id}))break;best=e}return best}
function cards(){var m=document.querySelector('main')||document.body,seen={},out=[];[].forEach.call(m.querySelectorAll('h3'),function(h){var a=h.closest('a[href*="/products/"]');if(!a)return;var id=pid(a);if(!id||seen[id])return;var c=cardOf(a,id);if(!c)return;var t=txt(c);if(/To jest polecany produkt/i.test(t))return;seen[id]=1;
  var pr=/Cena\s*(\d[\d\s]*,\d\d)\s*zł/.exec(t),un=/\((\d[^()]*zł\/[^()]+)\)/.exec(t);var of=/Nazwa oferty:\s*(.+?)\s*,?\s*\.\s*Kliknij/.exec(t)||/(\d+% taniej)/.exec(t);out.push({id:id,y:window.scrollY,pm:of?of[1].trim():/cena przed obniżką/.test(t)?'promocja':'',mr:/Produkt mrożony/i.test(t),n:txt(h),pr:pr?pr[1]:'',un:un?un[1]:'',q:qty(c),ok:!!addB(c)||qty(c)>0})});return out}
function find(id){var r=null;[].some.call((document.querySelector('main')||document.body).querySelectorAll('h3'),function(h){var a=h.closest('a[href*="/products/"]');if(a&&pid(a)===id){r=cardOf(a,id);return !!r}});return r}
function btns(c){return [].filter.call(c.querySelectorAll('button'),function(b){return !b.disabled})}
function addB(c){return btns(c).filter(function(b){return /^Dodaj( produkt .* do koszyka)?$/i.test(lab(b))})[0]}
function spin(c){return c.querySelector('[role=spinbutton],input[type=number]')}
function qty(c){var s=spin(c);if(s){var v=parseFloat(String(s.value||s.getAttribute('aria-valuenow')||txt(s)).replace(',','.'));if(v>0)return v}var m=/ilość tej pozycji:\s*(\d+)/i.exec(txt(c));return m?+m[1]:0}
function incB(c){var b=btns(c).filter(function(x){return /^Zwiększ/i.test(lab(x))})[0];return b||null}
function login(){return [].some.call(document.querySelectorAll('[role=dialog] h1,[role=dialog] h2'),function(h){return /Twój adres|Zaloguj/i.test(txt(h))})}
/* sklep renderuje tylko widoczne karty, więc zbieram je przewijając */
async function gather(first){var m={},out=[],add=function(l){var k=0;l.forEach(function(c){if(!m[c.id]){m[c.id]=1;out.push(c);k++}});return k},q=location.search,my=run;add(first);if(!first.length)return out;
  /* ta sama fraza drugi raz: strona może stać na dole listy, a zbieram od góry */
  if(window.scrollY>0){window.scrollTo(0,0);await wait(250);add(cards())}
  /* telefon mieści 2-3 karty i rysuje je z opóźnieniem: po każdym przewinięciu czekam na nowe, a kończę dopiero, gdy dwa razy z rzędu nic nie doszło */
  for(var i=0,none=0;i<16&&out.length<16&&none<2&&my===run;i++){V.beat=Date.now();var b=window.scrollY;window.scrollTo(0,b+Math.round(window.innerHeight*.6));var got=await until(function(){return add(cards())},900);none=got?0:none+1;await wait(got?90:0);add(cards());if(window.scrollY===b)break;if(location.search!==q)break}
  window.scrollTo(0,0);await wait(120);return out}
async function reach(c){if(find(c.id))return true;/* karta z innego wyszukiwania niż to na ekranie */if(c.sq&&curQ()!==nrm(c.sq)){await search(c.sq);if(find(c.id))return true}window.scrollTo(0,c.y||0);if(await until(function(){return find(c.id)},2500))return true;for(var i=0;i<14;i++){V.beat=Date.now();window.scrollTo(0,Math.round(i*window.innerHeight*.6));await wait(220);if(find(c.id))return true}return false}
/* sklep ma limity: najwyżej jedno wyszukiwanie na kilka sekund, a po captchy jeszcze wolniej */
var GAP=4000,REST=60000,KT='planer.tempo',T=ls.get(KT)||{};
/* tempo i ślad blokady trzymam osobno od listy: nowa lista ich nie kasuje */
function tz(){ls.set(KT,T)}
async function slow(){var my=run,cap=Date.now()-(T.ca||0)<36e5?T.cap||0:0,g=GAP*(1+Math.min(2,cap)),d=(T.ls||0)+g-Date.now();if(Date.now()-(T.ls||0)>3e5)T.n=0;
  /* co 30 wyszukiwań minuta przerwy */
  if(V.mode==='auto'&&(T.n||0)>=30){T.n=0;V.rest=1;draw();for(var e=Date.now()+REST;Date.now()<e&&my===run;){V.beat=Date.now();await wait(500)}V.rest=0;if(my===run)draw()}
  else if(d>0&&d<=g){await wait(d);V.beat=Date.now()}if(my===run){T.ls=Date.now();T.n=(T.n||0)+1;tz()}}
/* strona „403” zamiast sklepu: Auchan wstrzymał ruch z tego telefonu. Kończę od razu, niczego nie ponawiam. */
function blocked(){return !sinput()&&/403 error|request blocked|request could not be satisfied/i.test((document.body?document.body.textContent:'').slice(0,1500))}
var BL='Auchan wstrzymał na jakiś czas ruch z tego telefonu, bo wyszukiwań było za dużo. Nic nie zginęło: koszyk jest w sklepie, a Planer pamięta postęp. Zamknij tę kartę, nie odświeżaj jej i wróć za co najmniej pół godziny.';
function halt(m){run++;delete L.go;delete L.sn;V.scan=null;V.mode='';V.busy=false;V.cards=null;V.swap=null;V.started=true;V.open=true;V.msg=m;if(!left())L.at=L.i.length;save();draw()}
async function search(q){V.beat=Date.now();
  var nq=nrm(q),prev=cards().map(function(c){return c.id}).join();if(curQ()===nq&&prev)return cards();
  var my=run;await slow();if(my!==run)return [];var inp=await until(sinput,9000);if(!inp)throw 'blok';
  var set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;inp.focus({preventScroll:true});set.call(inp,q);inp.dispatchEvent(new Event('input',{bubbles:true}));await wait(250);
  var b=[].filter.call(sbox().querySelectorAll('button'),function(x){return /^Wyszukaj/i.test(lab(x))})[0]||sbox().querySelector('button[type=submit]');if(b)b.click();
  if(!await until(function(){return curQ()===nq},6000)){if(!sinput())throw 'blok';if(V.mode==='auto'&&!V.scan)L.go=Date.now();V.beat=T.ls=Date.now();tz();save();location.assign('/search?q='+encodeURIComponent(q));await wait(20000);throw 'blok'}
  var t0=Date.now(),last='',since=0;
  var r=await until(function(){var c=cards(),k=c.map(function(x){return x.id}).join();if(k!==last){last=k;since=Date.now();return null}if(!k)return Date.now()-t0>5000?[]:null;if(k===prev&&Date.now()-t0<2500)return null;return Date.now()-since>450?c:null},12000);
  if(!(r&&r.length)&&!sinput())throw 'blok';try{inp.blur()}catch(e){}V.em=r&&r.length?0:(V.em||0)+1;if(V.em>=5&&V.mode==='auto')throw 'pusto';return r||[]}
function decB(c){return btns(c).filter(function(x){return /^(Zmniejsz|Usuń)/i.test(lab(x))})[0]||null}
async function drop(id,goal){var my=run,c=find(id);if(!c)return -1;var q=qty(c),g=0;while(my===run&&q>goal&&g++<40){c=find(id);var b=c&&decB(c);if(!b)break;b.click();var was=q,nq=await until(function(){var x=find(id);if(!x)return null;var v=qty(x);return v<was?{v:v}:null},8000);if(!nq)break;q=nq.v;await wait(350)}return q}
/* dokłada do docelowej ilości i sprawdza stan koszyka na karcie po każdym kliknięciu */
async function put(id,goal){var my=run,c=find(id);if(!c)return 0;var q=qty(c),guard=0;while(my===run&&q<goal&&guard++<40){c=find(id);if(!c)break;var b=q>0?incB(c):addB(c);if(!b)break;b.click();var was=q,nq=await until(function(){var x=find(id),v=x?qty(x):0;return v>was?v:null},8000);if(!nq)break;q=nq;V.beat=Date.now();await wait(350)}return q}
/* ---- dopasowanie ---- */
/* pod jaką nazwą sklep trzyma to, co w przepisach nazywa się inaczej */
var NM=[[/^kumin/,'kmin rzymski mielony'],[/kajmak/,'kajmak masa krówkowa'],[/^wanilia|cukier wanil|ekstrakt.*wanil/,'cukier z wanilią'],[/^olej( roslinny| do smazenia)?$/,'olej rzepakowy'],[/^platki chil|^chil\w* (platki|w platkach)/,'chili kruszone'],[/^cukier (trzcin|braz)/,'cukier trzcinowy'],[/^pestki slon/,'słonecznik łuskany'],[/^curry( w proszku| mielone|$)|^przyprawa curry/,'curry mieszanka przyprawowa'],[/^bob(u)?$/,'bób mrożony'],[/^wolowin\w* (gulasz|na gulasz)|^gulasz wolow/,'gulasz wołowy']];
function size(n){var s=nrm(n).replace(/,/g,'.'),m=/(\d+)\s*x\s*(\d+(?:\.\d+)?)\s*(kg|g|ml|l)\b/.exec(s),f=1,a;if(m){f=+m[1];a=[0,m[2],m[3]]}else{var re=/(\d+(?:\.\d+)?)\s*(kg|g|ml|l|sztuk\w*|szt)\b/g,x;while((x=re.exec(s)))a=x;if(!a)return null}
  var v=f*parseFloat(a[1]);return a[2]==='kg'?{v:v*1000,u:'g'}:a[2]==='l'?{v:v*1000,u:'ml'}:/^szt/.test(a[2])?{v:v,u:'szt.'}:{v:v,u:a[2]}}
/* warzywa i owoce liczone w sztukach, sprzedawane na wagę: typowa waga sztuki w gramach */
var WG=[[/^cebul/,110],[/^szalot/,30],[/^march/,90],[/^jabl/,180],[/^grusz/,180],[/^cytryn/,110],[/^limon/,70],[/^pomaran/,200],[/^mandaryn/,80],[/^banan/,170],[/^por$|^pory/,250],[/^batat/,300],[/^ogor/,250],[/^granat/,350],[/^pietruszk/,90],[/^chili/,15],[/^pak/,250],[/^ziemn/,120],[/^papryk/,200],[/^pomidor/,120],[/^burak/,150],[/^awokad/,200],[/^salat/,400],[/^mango/,350],[/^kiwi/,90],[/^baklaz/,300],[/^cukini/,300]];
function piece(it){return it.u==='szt.'&&/^\d+([.,]\d+)? szt\.?($| )/.test(it.l)}
function wg(it){var n=nrm(it.n),f=WG.filter(function(w){return w[0].test(n)})[0];return f?f[1]:0}
function mass(u){return u==='g'||u==='ml'}
/* ile gramów, mililitrów albo sztuk trzeba, w jednostce tego produktu; 0 = nie wiadomo */
function want(it,z){if(!z||!(it.need>0))return 0;if(z.u===it.u||(mass(z.u)&&mass(it.u)))return it.need;if(piece(it)&&mass(z.u))return it.need*wg(it);return 0}
/* podczas sprawdzania „taniej” porównuję bez zapamiętanego wyboru; samych wyborów nie ruszam */
function mem(it){return V.scan?null:W[it.k]}
function packs(it,c){var w=mem(it),z=size(c.n),t=want(it,z);if(w&&w.id===c.id&&w.r&&it.need>0)return cl(it.need*w.r);if(t)return cl(t/z.v);if(piece(it)&&z&&mass(z.u)||bag(it,c))return 1;return it.p}
/* ile zaproponować w panelu: to, czego jeszcze brakuje w koszyku */
function prop(it,c){var g=packs(it,c);return V.swap&&V.swap.k===it.k&&V.swap.id?g:Math.max(1,g-Math.max(0,(c.q||0)-taken(c.id,it)))}
/* sztuki tego produktu, które już poszły na poczet innych pozycji listy */
function taken(id,it){var n=0;L.i.forEach(function(x){var z=L.res[x.k];if(x!==it&&z&&z.id===id)n+=z.g||0});return n}
/* w sztukach, a w nazwie tylko „siatka”, „tacka”: nie wiadomo, ile w środku */
function bag(it,c){return piece(it)&&!size(c.n)&&/siatk|opakow|tack|work|worecz|paczk/.test(nrm(c.n))}
function cl(x){return Math.min(30,Math.max(1,Math.ceil(x-0.1)))}
function words(s){return nrm(s).split(/[^a-z0-9]+/).filter(function(w){return (w.length>2||/^\d\d$/.test(w))&&!/^(dla|typu|oraz|bez|lub)$/.test(w)})}
/* marki środków czystości: w sklepie nazwa zaczyna się od „Płyn…”, „Żel…”, a marka jest na końcu */
var BR=/^(kret|domestos|pronto)$/;
/* „Czosnek” to nie „Czosnek granulowany”: takie trafienia nigdy nie idą automatem */
var PRZ=/^(prazon|granul|susz|marynow|mroz|chips|sos$|przypraw|smak|napoj|prosz|krem(y|u)?$|zup|baton|ciast|herbat|sok$|konserw|kiszon|pasteryz|wedzon|sterylizow|karm|szampon|plyn|przecier|konfitur|dzem|deser|danie|salatk)/;
/* inna postać tego samego: nie zamieniam na nią sam, nawet gdy tańsza */
var FORM=/^(lekk|tart|wiork|instant|laktoz|sztuczn|platk|slupk|pepper|bukiet|mieszank|zestaw|bezglut|kostk|topion|light|bezlakt|wegan|roslin|mini|smazon|pieczon|panier|mielon|pikant|trufl|wanil|czekol|truskaw|malin|kokos|orzech|miod|ziol|czosn|chrupi|odtluszcz|slodzon|serow|kanapk|drob|bez$|dziec|junior|klarow|owsian|migdal|sojow|zageszcz|skonden|kozi|puder|trzcin|jasmin|basmat|brazow|dzik|razow|pelnozi|orkisz|zytni|bialko|grill|marmol|kotlet|rozdrob|zero$|kulecz|talark|pieca$|chrup|solon|wysokobial)/;
/* zasady jakości: no = nigdy automatem, yes = szukaj najpierw wśród tych */
var QR=[{t:/^jaj/,no:/sciolk|klatk/,yes:/wolnego wybiegu|wolnym wybiegu|ekolog|\bbio\b/},{t:/kurcza|podudzi|udk/,no:/\bmap\b|\bluz/,yes:/grzed|zagrod|bez antybiotyk/}],NOQ=/seropodob|czekoladopodob|masloplod|miks tluszcz|mix tluszcz|produkt do smarow|o smaku|imitacj|wyrob garmaz|wanilinow/;
function rule(it){var n=nrm(it.n);if(it.c==='sosy'||/przypraw|bulion|rosol/.test(n))return;return QR.filter(function(x){return x.t.test(n)||x.t.test(n.split(' ').pop())})[0]}
function pct(s){var m=/(\d+(?:[.,]\d+)?) ?%/.exec(s);return m?parseFloat(m[1].replace(',','.')):null}
/* „bez soli” i „bez dodatku soli” to niesolone, a „solone” to przeciwieństwo; tak samo z cukrem */
function syn(s){s=nrm(s);if(/pomid/.test(s)&&!/koktajl/.test(s))s=s.replace('cherry','koktajlowe');return s.replace(/bez (dodatku )?soli/g,'niesolone').replace(/bez (dodatku )?cukru|niesl?odzon\w*/g,'nieslodzone')}
function anti(a,b){a=syn(a);b=syn(b);return /niesol/.test(a)&&!/niesol/.test(b)&&/\bsolon|\bslon[aey]|z sola\b/.test(b)||/\bsolon/.test(a)&&/niesol/.test(b)||/nieslodz/.test(a)&&!/nieslodz/.test(b)&&/\bslodzon/.test(b)}
function score(q,it,c,ix){var a=words(syn(q)),b=words(syn(c.n)),md=function(w){var k=/^\d/.test(w)?w:w.slice(0,Math.max(4,w.length-2));return function(x){return x.indexOf(k)===0&&!(w==='sezam'&&/^sezamk/.test(x))&&(w.length>4||x.length<=w.length+2)&&(!/ow(y|a|e|ego|ej|ych)$/.test(x)||/ow/.test(w))}},mt=function(w){return b.some(md(w))},hit=a.filter(function(w){return mt(w)||c.mr&&/^mroz/.test(w)}).length/(a.length||1),s=hit*3-ix*.06,nn=nrm(c.n);
  if(a[0]&&b[0]&&b[0].indexOf(a[0].slice(0,4))===0)s+=.5;var z=size(c.n);if(z&&it.pk&&(z.u===it.u||mass(z.u)&&mass(it.u)))s+=.6*Math.min(z.v,it.pk)/Math.max(z.v,it.pk);if(/^bio\b| bio /.test(nn))s-=.3;
  var br=it.c==='dom'&&BR.test(a[0]||''),ps=b.some(function(x){return PRZ.test(x)&&!(br&&/^plyn/.test(x))&&!(/przypraw/.test(q)&&/^susz/.test(x))&&!(it.c==='sosy'&&/^przypraw/.test(x)&&/mirin|mieszank/.test(nn))&&!(/^sos$/.test(x)&&/pesto/.test(nn))&&!(it.c==='napoje'&&/^(napoj|sok$)/.test(x))&&!(/^prazon/.test(x)&&/orze|pistacj|migdal|nerkow/.test(nrm(it.n)))&&!(/^konserw/.test(x)&&/puszk/.test(nrm(it.n)))&&!a.some(function(w){return w.slice(0,4)===x.slice(0,4)})})||c.mr&&!/mroz/.test(nrm(it.n+' '+q)),p0=pct(it.n),p1=pct(c.n),ru=rule(it);if(p0!=null&&p1!=null&&p0!==p1||anti(it.n,c.n)||/korzen/.test(nrm(it.n))&&/natka|pecz|lisc/.test(nn))ps=true;
  var bf=words(nn.split(/ (?:z|ze|w|o|na bazie|do) /)[0]);/* „Filet z łososia” to łosoś */var gen=bf.length&&bf.every(function(x){return /^(filet|kotlet|piers|poledw|udk|udziec|plastr|platy|mieso|ser$|kawalk|100$)/.test(x)});if(!br&&!gen&&a[0]&&mt(a[0])&&!bf.some(md(a[0])))ps=true; /* „Serek ze szczypiorkiem” to nie szczypiorek */
  if(it.c==='warz'&&/^\d+ ?%|dzem|konfitur/.test(nn))ps=true;if(it.c==='warz'&&/\b(jogurt|skyr|serek|kefir|mus|shake|maslank)/.test(nn))ps=true;var fr=(it.c==='warz'||/swiez/.test(nrm(it.n)))&&!/kaffir/.test(nrm(it.n)),fg=/warzywa|owoce|swiez|na wage|pewni dobrego|grzyb|pecz|donicz|ziola|sztuka$|\d szt/.test(nn);if((fr||it.u==='pęcz.')&&z&&mass(z.u)&&z.v<=(fr?50:20)&&!fg)ps=true;if(NOQ.test(nn)||ru&&ru.no.test(nn))ps=true;if(ps)s-=1;
  return {s:s,hit:hit,ms:a.filter(function(w){return !mt(w)&&!(c.mr&&/^mroz/.test(w))}),bo:/^bio\b| bio /.test(nn),ps:ps,hd:!!a[0]&&mt(a[0]),gd:!!(ru?ru.yes.test(nn):it.c==='warz'&&fg),nf:it.c==='warz'&&!fg&&!/kaffir/.test(nn),fm:(it.c==='dom'?[]:b).filter(function(x){return ((FORM.test(x)&&!(/^wysokobial/.test(x)&&it.c!=='mieso'))||(/^jalap/.test(x)||/^chil/.test(x)&&!/^(sosy|warz|konw)$/.test(it.c)||/^czarn/.test(x)&&a[0]==='sezam'))&&!a.some(function(w){return w.slice(0,4)===x.slice(0,4)})}).map(function(x){return x.slice(0,5)}).concat(a.some(function(w){return /^zytn/.test(w)})&&/pszen/.test(nn)?['pszen']:[]).concat(/^smietan[aey]?$/.test(a[0]||'')&&b.some(function(x){return /^smietank/.test(x)})?['smietanka']:[]),hf:!!a[0]&&!!b[0]&&md(a[0])(b[0]),ly:+((/(\d) ?-?warstw/.exec(nn)||[])[1]||0)}}
/* promocja na kilka sztuk: ile trzeba wziąć i ile to razem kosztuje */
function multi(pm,p){var s=nrm(pm).replace(/,/g,'.'),m;if(!p)return null;if((m=/^(\d+)\+(\d+) za grosz/.exec(s)))return {k:+m[1]+ +m[2],t:m[1]*p+.01*m[2]};if((m=/^drugi (\d+)% taniej/.exec(s)))return {k:2,t:p+p*(1-m[1]/100)};if((m=/^(drugi|trzeci) za ([\d.]+) (zl|gr)/.exec(s)))return {k:m[1]==='drugi'?2:3,t:(m[1]==='drugi'?1:2)*p+m[2]*(m[3]==='gr'?.01:1)};if((m=/^(\d+) za ([\d.]+) zl/.exec(s))&&+m[1]>1)return {k:+m[1],t:+m[2]};return null}
function cost(c,n){var p=zl(c.pr),m=multi(c.pm,p);return m?Math.floor(n/m.k)*Math.min(m.t,m.k*p)+(n%m.k)*p:p*n}
var BERRY=/^(malin|truskaw|borow|jagod|wisni|porzecz|jezyn)/;
function zl(s){return s?parseFloat(s.replace(/\s/g,'').replace(',','.')):0}
function rank(it,q,cs){var w=mem(it);cs=cs.map(function(c,i){var r=score(q,it,c,i);for(var k in r)c[k]=r[k];c.s-=.7*Math.min(2,c.fm.length);c.mine=!!(w&&w.id===c.id);if(c.mine)c.s+=10;c.sv=0;c.best=false;c.kp=packs(it,c);c.ct=cost(c,c.kp);return c}).filter(function(c){return c.ok});
  cs.sort(function(a,b){return b.s-a.s});
  /* najtańszy koszt całej potrzeby wśród równorzędnych: te same słowa, ta sama postać, spełnione zasady jakości, bez BIO, chyba że wyjdzie najtaniej */
  if(cs[0]&&cs[0].mine)return cs;var top=cs.filter(function(c){return !c.ps})[0];if(!top)return cs;var eq=cs.filter(function(c){return !c.ps&&c.ct>0&&c.hit>=top.hit-.01&&c.fm.every(function(f){return top.fm.indexOf(f)>=0})&&(!top.ly||c.ly>=top.ly)}),gd=eq.filter(function(c){return c.gd});if(gd.length)eq=gd;if(!eq.length)return cs;if(!(it.need>0)&&eq.length>2&&!(it.c==='sosy'&&!/pasta|sos|krem|platki/.test(nrm(it.n)))&&it.c!=='piecz'){var sz=eq.map(function(c){var z=size(c.n);return z&&mass(z.u)?z.v:0}).filter(Boolean).sort(function(a,b){return a-b}),mm=sz[sz.length>>1];var e3=eq.filter(function(c){var z=size(c.n);return !z||!mass(z.u)||z.v>=mm*.45});if(e3.length)eq=e3}
  /* mięso i wędliny: podejrzanie tanie zwykle znaczy gorszy skład, więc nie schodzę poniżej 58% środkowej ceny */
  if(/^(mieso|got)$/.test(it.c)){var up=function(c){var z=size(c.n);return z?zl(c.pr)/z.v:c.ct},pc=eq.map(up).sort(function(a,b){return a-b}),md0=pc[pc.length>>1],e2=eq.filter(function(c){return up(c)>=md0*.58});if(e2.length)eq=e2}
  var mn=Math.min.apply(null,eq.map(function(c){return c.ct})),un=function(c){var z=size(c.n);return z?zl(c.pr)/z.v:c.ct},near=eq.filter(function(c){return c.ct<=mn*1.05}).sort(function(a,b){return un(a)-un(b)}),b=near[0];b.best=true;b.lone=eq.every(function(c){return c.bo})&&b.bo;b.chp=/^(mieso|got)$/.test(it.c)&&b!==top&&b.ct<top.ct*.7;if(b!==top){if(top.ct>b.ct+.005&&(!gd.length||top.gd))b.sv=Math.round((top.ct-b.ct)*100)/100;cs=[b].concat(cs.filter(function(c){return c!==b}))}return cs}
/* brakujące słowo może być tylko określeniem; gdy zmienia rodzaj (owsiane, sojowe, migdałowa, lasagne), to inny produkt */
var SOFT=/^(korzen|mrozon|luskan|swiez|zwykl|kidney|kartonik|rybki|dymk)/;
/* 2 = pewne, 1 = dodaję i proszę o sprawdzenie, 0 = nie dodaję */
function sure(it,c){if(!c)return 0;if(c.mine)return 2;if(/ dla [A-ZŁŚŻŹĆ]/.test(it.n))return 0;if(c.ps||rule(it)&&!c.gd)return 0;var z=size(c.n);if(c.nf)return c.hf&&c.hit>=.99?1:0;if(c.hit>=.99)return c.fm.length||it.c==='piecz'&&z&&z.u==='g'&&z.v<=120||bag(it,c)||c.lone||c.chp?1:/puszk/.test(nrm(it.n))&&!/puszk|konserw|zalew/.test(nrm(c.n))?1:piece(it)&&z&&mass(z.u)&&!wg(it)?1:2;return c.hd&&c.hit>=.5&&c.ms.every(function(w){return SOFT.test(w)})?1:0}
function why(it,c){var z=size(c.n);return c.hit<.99?'nazwa pasuje tylko częściowo':c.nf?'sprawdź, czy świeże':c.fm.length?'sprawdź rodzaj':c.lone?'widzę tylko BIO':c.chp?'dużo tańszy, zerknij na skład':bag(it,c)||it.c==='piecz'?'sprawdź ilość':/puszk/.test(nrm(it.n))&&!/puszk|konserw|zalew/.test(nrm(c.n))?'sprawdź, czy z puszki':piece(it)&&z&&mass(z.u)&&!wg(it)?'sprawdź ilość':''}
function phrase(it){var dk=it.k.replace(/^p_/,'');return (mem(it)||{}).q||(dk==='kret'&&!/zel/.test(nrm(it.n))?'':D[dk])||(NM.filter(function(x){return x[0].test(nrm(it.n))})[0]||[])[1]||it.n.replace(/ dla [A-ZŁŚŻŹĆ]\S*/g,' ').replace(/\(.*?\)/g,' ').split('/')[0].replace(/ (śwież\S*|suszon\S* na wagę|z puszki|w puszce|w kartoniku|w plastrach)(?= |$)/gi,' ').replace(/\s+/g,' ').trim()}
/* ---- przebieg ---- */
function item(){return L&&L.i[L.at]}
function left(){return L?L.i.filter(function(x){return !L.res[x.k]}).length:0}
function gone(r){return !r||r.s==='skip'||r.s==='brak'}
function next(){var i=L.at;for(var n=1;n<=L.i.length;n++){var j=(i+n)%L.i.length;if(!L.res[L.i[j].k]){L.at=j;save();return true}}L.at=L.i.length;save();return false}
function fail(e){if(blocked()){T.blk=Date.now();tz();halt(BL);return}V.busy=false;V.mode='';V.msg=e==='blok'?'Nie widzę wyszukiwarki Auchan. Jeśli sklep prosi o potwierdzenie albo logowanie, zrób to i dotknij „Szukaj”.':'Coś poszło nie tak. Dotknij „Szukaj”, żeby spróbować ponownie.';draw()}
/* pełna nazwa, a gdy nic pewnego nie da: krótsza; ocena zawsze według pełnej. my = numer przebiegu, null = przerwany */
async function look(it,q,my){var tag=function(l,x){l.forEach(function(c){c.sq=x});return l},A=tag(await gather(await search(q)),q),cs=rank(it,q,A);if(my!==run)return null;if(sure(it,cs[0]))return cs;var a=words(q),q2=a.length>2?a.slice(0,2).join(' '):a.length>1?a[0]:'';if(!q2)return cs;
  var B=tag(await gather(await search(q2)),q2),c2=rank(it,q,B);if(my!==run)return null;if(sure(it,c2[0])>0||!cs.length)return c2;
  /* nic pewnego: do wyboru pokazuję wyniki z obu wyszukiwań */
  var h={};A.forEach(function(c){h[c.id]=1});return rank(it,q,A.concat(B.filter(function(c){return !h[c.id]})))}
async function show(q){var it=item();if(!it){draw();return}var my=++run;V.q=q||phrase(it);V.cards=null;V.busy=true;V.msg='';V.n=0;V.sel='';draw();
  try{var c=q?rank(it,q,(await gather(await search(q))).map(function(x){x.sq=q;return x})):await look(it,V.q,my);if(!c||my!==run)return;V.cards=c;V.busy=false;draw()}catch(e){if(my===run)fail(e)}}
/* podpowiedzi: najpierw to, co naprawdę jest tym produktem, także mrożone; dopiero potem reszta */
/* tańszy, ale inny produkt: nigdy sam, tylko jako propozycja */
var SUB=[[/^feta/,/favita|typu greckiego|do salatek/,'podobny ser, ale nie grecka feta'],[/^parmez/,/grana padano|dziugas|twardy.*typu/,'inny twardy ser'],[/^halloumi/,/typu cypryj/,'ser typu cypryjskiego'],[/^maslo klar/,/ghee|klarowan/,'inna marka'],[/^krewet/,/koktajl/,'mniejsze krewetki']];
/* co się nie psuje i można wziąć na zapas */
function lasts(it){return /^(sosy|sucho|konw|dom|sniad|mroz|napoje)$/.test(it.c)&&!/swiez/.test(nrm(it.n))||/^maslo$/.test(nrm(it.n))}
/* ile sztuk nowego produktu daje tyle samo, co leży w koszyku; nigdy mniej, niż ktoś sam wybrał */
function eqv(it,r,b){var g=r.g||1,n0=packs(it,{id:'',n:r.n}),n1=packs(it,b),a=size(r.n),z=size(b.n);if(it.need>0&&g<=n0)return n1;var m=a&&z&&(a.u===z.u||mass(a.u)&&mass(z.u))?(a.v<=z.v*1.1&&a.v>=z.v*.9?g:Math.max(1,Math.ceil(g*a.v/z.v-.1))):g;return it.need>0?Math.max(n1,m):m}
/* propozycje do podsumowania: o = taniej teraz, z = na zapas */
function cheap(it,cs,c,g){var out=[],p=zl(c.pr),now=cost(c,g),z=size(c.n),t=want(it,z),u0=z&&z.v?now/(g*z.v):0;if(!p)return out;
  if(g>1&&t&&z.v*(g-1)<t&&t-z.v*(g-1)<=t*.12){var sv=now-cost(c,g-1);if(sv>=3)out.push({y:'o',id:c.id,n:c.n,pr:c.pr,g:g-1,sv:sv,w:'zabraknie ok. '+Math.round(t-z.v*(g-1))+' '+z.u})}
  var sb=SUB.filter(function(x){return x[0].test(nrm(it.n))})[0]||BERRY.test(nrm(it.n))&&!c.mr&&[0,/./,'mrożone zamiast świeżych'];if(sb){var l=cs.filter(function(x){return x.id!==c.id&&x.ok!==false&&(sb[0]?sb[1].test(nrm(x.n)):x.mr&&x.hf&&x.hit>=.99&&!x.bo)}).map(function(x){return {x:x,g:eqv(it,{g:g,n:c.n},x)}}).map(function(o){o.ct=cost(o.x,o.g);return o}).filter(function(o){return o.ct>0&&now-o.ct>=3&&o.ct<=now*.75}).sort(function(a,b){return a.ct-b.ct})[0];if(l)out.push({y:'o',id:l.x.id,n:l.x.n,pr:l.x.pr,g:l.g,sv:now-l.ct,w:sb[2]})}
  if(lasts(it)&&u0){var best=null;cs.forEach(function(x){if(x.ps||x.hit<.99||x.lone||x.bo||!x.fm.every(function(f){return c.fm.indexOf(f)>=0})||(x.ly||0)<(c.ly||0)||rule(it)&&!x.gd)return;var zz=size(x.n);if(!zz||zz.u!==z.u)return;var m=multi(x.pm,zl(x.pr)),k=m?m.k:1,tt=m?m.t:zl(x.pr),u=tt/(k*zz.v);if(k<=g&&x.id===c.id||!m&&zz.v<=z.v)return;if(u<=u0*(m?.8:.6)&&tt<=Math.max(now*3,15)&&tt<=40&&(!best||u<best.u))best={u:u,x:x,k:k,t:tt}});
    if(best)out.push({y:'z',id:best.x.id,n:best.x.n,pr:best.x.pr,g:best.k,sv:0,pc:Math.round((1-best.u/u0)*100),t:best.t,w:best.x.pm||'większe opakowanie'})}
  return out.map(function(o){o.sv=Math.round(o.sv*100)/100;return o})}
function alts(cs,c){var l=cs.filter(function(x){return x.id!==c.id&&x.hit>=.5&&(!x.ps||x.mr&&x.hf)}),h=l.filter(function(x){return x.hf});return (h.length?h:l).slice(0,3).map(function(x){return {n:x.n,pr:x.pr}})}
function done(it,c,q,goal,g,x){L.res[it.k]=Object.assign({g:g,s:q>=goal?'ok':'mniej',id:c.id,n:c.n,q:q,pr:c.pr,pm:c.pm||'',sv:c.sv||0},x||{});save()}
async function take1(i,j){var it=L.i[i],r=L.res[it.k]||{},o=(r.tn||[])[j];if(!o||V.busy)return;V.swap={k:it.k,id:r.id||'',g:o.id===r.id?r.g||0:r.o!=null?r.o:r.g||0,n:r.n||''};V.note='';V.started=true;L.at=i;V.q=phrase(it);V.cards=null;V.msg='';V.busy=true;var my=++run;draw();try{var cs=await look(it,V.q,my);if(!cs||my!==run)return;var c=cs.filter(function(x){return x.id===o.id})[0];V.busy=false;V.cards=cs;if(!c){V.msg='Tego produktu już nie ma w wynikach. Wybierz inny albo wróć bez zmian.';draw();return}V.sel=o.id;V.n=o.g;await pick(o.id,true)}catch(e){if(my===run)fail(e)}}
async function pick(id,once){var it=item(),c=(V.cards||[]).filter(function(x){return x.id===id})[0];if(!it||!c||V.busy)return;var n=V.sel===id&&V.n?V.n:prop(it,c),my=++run,old=V.swap&&V.swap.k===it.k&&V.swap.id?V.swap:null;V.busy=true;V.msg='';draw();
  try{await reach(c)}catch(e){if(my===run)fail(e);return}if(my!==run)return;var b0=find(id)?qty(find(id)):c.q;if(old&&old.id===id)b0=Math.max(0,b0-old.g);var q;if(old&&old.id===id&&b0+n<qty(find(id)||document.body))q=await drop(id,b0+n);else q=await put(id,b0+n);if(my!==run)return;if(q<b0+n&&q<=b0){V.busy=false;V.msg=login()?'Auchan pyta o adres lub logowanie. Zaloguj się, potem dotknij „Szukaj”.':'Auchan nie potwierdził dodania. Sprawdź koszyk i spróbuj jeszcze raz.';draw();return}
  var nt='';if(old&&old.id!==id){var oc=(V.cards||[]).filter(function(x){return x.id===old.id})[0],lf=-1;/* poprzedniego nie ma w tych wynikach: szukam go po nazwie, żeby nie został w koszyku */if(!oc&&old.n){try{oc=(await gather(await search(old.n))).filter(function(x){return x.id===old.id})[0]}catch(e){}if(my!==run)return}var ro=false;if(oc)try{ro=await reach(oc)}catch(e){}if(my!==run)return;if(ro){var oq=qty(find(old.id));lf=await drop(old.id,Math.max(0,oq-old.g));if(lf>Math.max(0,oq-old.g))lf=-1}if(my!==run)return;if(lf<0)nt='Nowy produkt dodany. Usuń w koszyku poprzedni: '+old.n+'.'}
  V.busy=false;V.swap=null;V.note=nt;if(!once){W[it.k]={id:c.id,n:c.n};if(it.need>0&&piece(it))W[it.k].r=n/it.need;if(nrm(V.q)!==nrm(it.n))W[it.k].q=V.q;ls.set(KW,W)}done(it,c,q,b0+n,n,{o:n,au:once?1:0});if(!old&&next())show();else{L.at=L.i.length;save();V.cards=null;draw()}}
/* sprawdza gotowy koszyk: nic nie zmienia, tylko zbiera propozycje tańszych zamian */
/* pozycje dodane automatem mają już porównane ceny; sprawdzam tylko resztę, żeby nie męczyć sklepu */
function scn(){return L.i.filter(function(x){var r=L.res[x.k];return !gone(r)&&!r.au})}
async function scan(){if(V.busy)return;var todo=scn(),my=++run,from=(L.sn||{}).n||0;V.em=0;V.mode='auto';V.scan={n:from,t:from+todo.length,sv:0};V.busy=true;V.msg='';V.note='';V.swap=null;V.beat=Date.now();
  try{for(var t=0;t<todo.length;t++){var it=todo[t],r=L.res[it.k];V.scan.n=from+t;V.scan.it=it;V.beat=Date.now();L.sn={n:from+t,at:Date.now(),x:(L.sn||{}).x||0};save();draw();var cs=await look(it,phrase(it),my);if(!cs||my!==run)return;if(!cs.length)continue;
    var c=cs.filter(function(x){return x.id===r.id})[0],b=cs[0],out=c?cheap(it,cs,c,r.g||1):[],now=cost(c||r,r.g||1);
    if(b&&b.id!==r.id&&sure(it,b)===2){var g=eqv(it,r,b),ct=cost(b,g),tak=c&&c.fm.join()===b.fm.join()&&c.mr===b.mr&&c.bo===b.bo&&c.ly===b.ly;if(ct>0&&now-ct>=.5)out.unshift({y:'o',id:b.id,n:b.n,pr:b.pr,g:g,sv:Math.round((now-ct)*100)/100,w:tak?'ten sam rodzaj':'pasuje do listy, porównaj nazwę'})}
    var h={};r.tn=out.filter(function(o){var k=o.id+o.g;return h[k]?false:h[k]=1});r.au=1;V.scan.sv+=Math.max.apply(null,[0].concat(r.tn.filter(function(o){return o.y==='o'}).map(function(o){return o.sv})));save()}}
  catch(e){if(my===run){if(e==='blok')pause();else if(e==='pusto')halt(PU);else endScan('Coś poszło nie tak. Możesz poszukać jeszcze raz.')}return}
  if(my!==run)return;endScan('')}
/* koniec albo przerwanie sprawdzania: wracam do podsumowania z tym, co już znalazłem */
function endScan(m){run++;delete L.sn;V.scan=null;V.mode='';V.busy=false;V.cards=null;V.msg=m;L.at=L.i.length;save();draw()}
var PU='Sklep kilka razy z rzędu nie pokazał żadnych wyników, więc przerywam, zamiast go męczyć. Sprawdź zasięg i wróć za jakiś czas. Postęp jest zapisany.';
async function auto(){if(V.busy)return;V.scan=null;delete L.sn;delete L.go;V.beat=Date.now();var my=++run,todo=L.i.filter(function(x){return !L.res[x.k]}).concat(L.i.filter(function(x){return (L.res[x.k]||{}).s==='brak'}));V.em=0;V.mode='auto';V.busy=true;V.msg='';V.note='';V.swap=null;var tn=todo.length,was0=L.w0||(L.w0={});
  try{for(var t=0;t<todo.length;t++){var it=todo[t],again=t>=tn;L.at=L.i.indexOf(it);save();V.q=phrase(it);V.cards=null;V.beat=Date.now();draw();var cs=await look(it,V.q,my);if(!cs||my!==run)return;var c=cs[0];
    var lv=sure(it,c);if(!lv){L.res[it.k]={s:'brak',al:alts(cs,{id:''})};/* zupełnie pusto: to może być zasięg, próbuję jeszcze raz na końcu */if(!cs.length&&!again)todo.push(it);save();continue}
    var g=packs(it,c),w0=taken(c.id,it);await reach(c);if(my!==run)return;var q0=find(c.id)?qty(find(c.id)):0;if(was0[it.k]&&was0[it.k].id===c.id)q0=Math.min(q0,was0[it.k].q);else was0[it.k]={id:c.id,q:q0};save();var q=await put(c.id,w0+g);if(my!==run)return;
    /* sklep nie potwierdził kliknięcia (słaby zasięg, przeładowana karta): próbuję jeszcze raz na końcu listy */
    if(q<1){if(login()||!again&&(t===0||V.miss)){V.mode='';V.busy=false;V.cards=cs;V.miss=0;V.msg=login()?'Auchan pyta o adres lub logowanie. Zaloguj się i uruchom automat ponownie.':'Auchan nie potwierdził dodania. Zatrzymałem automat.';draw();return}V.miss=1;L.res[it.k]={s:'brak',nd:1,al:alts(cs,{id:''})};if(!again)todo.push(it);save();continue}
    V.miss=0;delete was0[it.k];done(it,c,q,w0+g,g,{o:Math.max(0,Math.min(g,q-q0)),tn:cheap(it,cs,c,g),al:alts(cs,c),au:1,spr:lv<2?why(it,c):''});await wait(700+Math.random()*600)}}
  catch(e){if(my!==run)return;if(e==='pusto'){if(left()){halt(PU);return}}else{if(e==='blok')pause();else fail(e);return}}
  if(my!==run)return;V.mode='';V.busy=false;V.cards=null;L.at=L.i.length;save();draw()}
/* ---- człowiek potrzebny ---- */
/* Czy sklep pokazuje sprawdzenie „jesteś człowiekiem”. Skrypt go nie dotyka: odsłania stronę i czeka. */
function big(e){var b=e.getBoundingClientRect();return b.width>=200&&b.height>=90&&b.bottom>0&&b.top<window.innerHeight&&getComputedStyle(e).visibility!=='hidden'}
function human(){var T=/potwierd[zź], że jesteś człowiekiem|nie jestem robotem|jesteś robotem|verify you are human|human verification/i;if(T.test(document.title))return true;
  return [].some.call(document.querySelectorAll('iframe[src*="captcha"],iframe[src*="challenge"],iframe[title*="captcha" i],awswaf-captcha,[id*="captcha" i],[class*="captcha" i]'),big)||[].some.call(document.querySelectorAll('h1,h2,[role=dialog],dialog'),function(e){return T.test(txt(e).slice(0,600))&&e.getBoundingClientRect().height>0})}
function pause(){if(blocked()){T.blk=Date.now();tz();halt(BL);return}if(human()){T.cap=(Date.now()-(T.ca||0)<36e5?T.cap||0:0)+1;T.ca=Date.now();tz()}V.cz=Date.now();run++;V.busy=false;V.cards=null;V.msg='';V.mode='czeka';V.open=true;V.started=true;if(!V.scan)L.go=Date.now();save();draw()}
var bad=0,calm=0;
setInterval(function(){if((V.mode==='auto'||V.mode==='czeka')&&blocked()){T.blk=Date.now();tz();halt(BL);return}if(V.mode==='auto'){bad=human()?bad+2:sinput()?0:bad+1;if(bad>=5||human()&&bad>=2){bad=0;calm=0;pause()}
    /* bezpiecznik: bez postępu nie trzymam nikogo przed zasłoną */
    else if(Date.now()-V.beat>30000){if(V.scan){endScan('Sprawdzanie stanęło. Koszyk jest bez zmian, możesz poszukać jeszcze raz.');return}run++;V.scan=null;V.busy=false;V.mode='';V.cards=null;V.msg='Automat stanął. Zobacz, co pokazuje sklep, i dotknij „Dalej automatem”.';draw()}}
  else if(V.mode==='czeka'){awake();calm=!human()&&sinput()&&document.readyState==='complete'?calm+1:0;if(calm>=3){calm=0;V.mode='';if(T.cap>1&&Date.now()-(T.ca||0)<36e5){T.cap=1;tz();halt('Auchan drugi raz prosił o potwierdzenie. To znak, że wyszukiwań jest za dużo. Najlepiej zrób teraz pół godziny przerwy, postęp jest zapisany.')}else if(V.scan)scan();else auto()}}},500);
/* strona przeładowana w trakcie zamiany: wracam do podsumowania, nie do pojedynczej pozycji */
if(L&&!left()&&L.at<L.i.length){L.at=L.i.length;save()}
/* przeładowanie w trakcie sprawdzania: ruszam od tej samej pozycji, najwyżej kilka razy */
if(L&&L.sn){if(Date.now()-L.sn.at<3e5&&(L.sn.x=(L.sn.x||0)+1)<=6){V.scan={n:L.sn.n,t:0,sv:0};V.mode='czeka';V.open=true;V.started=true}else delete L.sn;save()}
else if(L&&L.go&&Date.now()-L.go<9e5&&left()){V.mode='czeka';V.open=true;V.started=true}
if(L&&blocked()){delete L.go;delete L.sn;T.blk=Date.now();tz();save();V.scan=null;V.mode='';V.open=true;V.started=true;V.msg=BL}
else if(L&&T.blk&&Date.now()-T.blk<18e5){delete L.go;delete L.sn;save();V.scan=null;V.mode='';V.msg='Niedawno Auchan wstrzymał ruch z tego telefonu. Lepiej poczekaj, aż minie pół godziny, zanim ruszysz dalej.'}
/* ---- wygląd ---- */
var host=document.createElement('div');host.id='planer-auchan';host.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:2147483647;pointer-events:none';document.documentElement.appendChild(host);var R=host.attachShadow({mode:'open'});
var CSS=':host{all:initial}*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}.w{font:16px/1.4 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;color:#14211b;pointer-events:none;display:flex;justify-content:center;padding:0 8px calc(env(safe-area-inset-bottom,0px) + 8px)}.p,.f{pointer-events:auto}.f{position:fixed;left:env(safe-area-inset-left,0px);top:38%;width:44px;min-height:112px;border:0;padding:12px 0;border-radius:0 16px 16px 0;background:#17734f;color:#fff;box-shadow:0 4px 16px rgba(0,0,0,.3);display:flex;align-items:center;justify-content:center}.f span{writing-mode:vertical-rl;transform:rotate(180deg);font:600 14px/1 -apple-system,system-ui,sans-serif;white-space:nowrap}.p{width:min(460px,100%);max-height:62vh;display:flex;flex-direction:column;background:#f6f8f5;border-radius:24px;box-shadow:0 10px 40px rgba(0,0,0,.35);overflow:hidden}.h{display:flex;align-items:center;gap:8px;padding:12px 14px 6px}.h b{flex:1;font-size:15px}.b{overflow:auto;-webkit-overflow-scrolling:touch;padding:0 14px 12px}button{font:inherit;color:inherit;cursor:pointer}.x{display:grid;place-items:center;padding:0;width:44px;height:44px;border:0;border-radius:50%;background:rgba(20,33,27,.08);font-size:18px;flex:none}.n{font-size:20px;font-weight:700;letter-spacing:-.01em;margin:2px 0 0}.m{color:#55655c;font-size:14px;margin:2px 0 8px}.s{display:flex;gap:8px;margin:0 0 8px}.s input{flex:1;min-width:0;font:inherit;padding:10px 12px;border-radius:12px;border:1px solid #d3dbd4;background:#fff;color:inherit}.g{border:0;border-radius:12px;background:#17734f;color:#fff;font-weight:600;padding:10px 14px;min-height:44px}.l{border:0;border-radius:12px;background:rgba(20,33,27,.08);font-weight:600;padding:10px 14px;min-height:44px}.c{background:#fff;border:1px solid #dfe5df;border-radius:16px;padding:10px 12px;margin:0 0 8px}.c.t{border:2px solid #17734f}.c u{text-decoration:none;font-size:12px;font-weight:700;color:#17734f;display:block}.c span{display:block;font-weight:600;line-height:1.3}.r{display:flex;align-items:center;gap:6px;margin-top:6px}.r small{flex:1;color:#55655c;font-size:13.5px;line-height:1.3}.r .q{width:44px;padding:0}.r i{font-style:normal;min-width:24px;text-align:center;font-weight:600}.e{background:#fdecd8;color:#7a3e06;border-radius:12px;padding:10px 12px;margin:0 0 8px;font-size:14.5px}.a{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 0}.a button,.a a{flex:1 1 40%;text-align:center;text-decoration:none}.bar{height:4px;border-radius:2px;background:rgba(20,33,27,.1);margin:0 14px 8px;overflow:hidden}.bar i{display:block;height:100%;background:#17734f}ul{margin:0;padding:0;list-style:none}li{padding:8px 0;border-top:1px solid #dfe5df;font-size:14.5px}li small{display:block;color:#55655c}li{display:flex;gap:10px;align-items:center}li div{flex:1;min-width:0}h4{margin:14px 0 2px;font-size:14px}summary{min-height:44px;display:flex;align-items:center;font-weight:600;color:#17734f}button:disabled{opacity:.45}.p.tp{position:fixed;top:env(safe-area-inset-top,0px);left:0;right:0;width:auto;height:20px;border-radius:0;flex-direction:row;align-items:center;gap:10px;padding:0 10px;background:#17734f;color:#fff;font:600 12px/20px -apple-system,system-ui,sans-serif;box-shadow:none;white-space:nowrap}.tp button{border:0;background:none;color:inherit;font:inherit;text-decoration:underline;padding:0 8px 0 0;height:20px}.tp span{overflow:hidden;text-overflow:ellipsis}.z{pointer-events:auto;position:fixed;inset:0;background:#eef2ed;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:calc(env(safe-area-inset-top,0px) + 20px) 24px calc(env(safe-area-inset-bottom,0px) + 20px);text-align:center;touch-action:none}.z svg{width:168px;height:168px;margin:0 0 10px}.z svg circle{fill:none;stroke-width:9;stroke:rgba(20,33,27,.1)}.z svg .on{stroke:#17734f;stroke-linecap:round}.z svg text{font:700 26px -apple-system,system-ui,sans-serif;fill:currentColor}.z .n{font-size:24px}.z .m{font-size:15px;max-width:320px}.z ul{width:min(340px,100%);text-align:left;margin:10px 0 0;min-height:132px}.z li{border:0;padding:5px 0;color:#55655c;font-size:14.5px;gap:8px}.z li b{flex:none;color:#17734f;width:18px}.z li span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.z .a{width:min(340px,100%);margin-top:14px}@media(prefers-color-scheme:dark){.z{background:#101613}.z svg circle{stroke:rgba(255,255,255,.12)}.z svg .on{stroke:#4cc38a}.z li{color:#a3b1a8}.z li b{color:#6fd6a4}.w{color:#e9efea}.p{background:#161d19}.c,.s input{background:#202924;border-color:#33403a}.c.t{border-color:#4cc38a}.c u{color:#6fd6a4}.m,.r small,li small{color:#a3b1a8}.x,.l{background:rgba(255,255,255,.12)}li{border-color:#33403a}summary{color:#6fd6a4}.e{background:#4a2d10;color:#ffd9ad}}';
/* ekran nie gaśnie, gdy automat pracuje; przy oszczędzaniu energii telefon może odmówić i wtedy nic się nie dzieje */
var wl=null,wa=0;function awake(){var on=V.mode==='auto'||V.mode==='czeka'&&Date.now()-(V.cz||0)<18e4;if(!on){if(wl){wl.release().catch(function(){});wl=null}return}if(wl&&!wl.released||wa||!navigator.wakeLock||document.visibilityState!=='visible')return;wa=1;navigator.wakeLock.request('screen').then(function(x){wa=0;wl=x;if(!V.mode)awake()},function(){wa=0})}
document.addEventListener('visibilitychange',awake);
function draw(){awake();var h,it=item(),tot=L?L.i.length:0,dn=L?Object.keys(L.res).length:0,y=(R.querySelector('.b')||{}).scrollTop||0,sm=draw.k===(it&&it.k)+V.busy;draw.k=(it&&it.k)+V.busy;
  if(V.mode==='auto'&&!V.peek){R.innerHTML='<style>'+CSS+'</style><div class="w">'+cover(it,dn,tot)+'</div>';return}
  /* captcha sklepu zajmuje prawie cały ekran, z przyciskiem na samym dole: zostaje tylko pasek 20 px u góry */
  if(V.mode==='czeka'){R.innerHTML='<style>'+CSS+'</style><div class="p tp" role="status"><button data-a="stop">Zatrzymaj</button><span>Planer czeka na potwierdzenie · '+dn+' z '+tot+'</span></div>';return}
  if(!V.open){h='<button class="f" data-a="open" aria-label="Otwórz panel Planera'+(L?', '+dn+' z '+tot:'')+'"><span>Planer'+(L?' '+dn+'/'+tot:'')+'</span></button>'}
  else{h='<div class="p" role="region" aria-label="Planer"><div class="h"><b>'+(L?'Z Planera: '+dn+' z '+tot:'Planer')+'</b><button class="x" data-a="min" aria-label="Zwiń do boku"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14.5 6l-6 6 6 6"/></svg></button></div>'+(L?'<div class="bar"><i style="width:'+(tot?dn/tot*100:0)+'%"></i></div>':'')+'<div class="b">'+(V.msg?'<div class="e" role="status">'+esc(V.msg)+'</div>':'');
    if(blocked()){if(!V.msg)h+='<div class="e" role="status">'+esc(BL)+'</div>'}
    else if(!L)h+='<p class="m">Nie mam jeszcze listy. Otwórz Auchan przyciskiem w Planerze albo wklej listę, którą Planer skopiował.</p><button class="g" data-a="paste">Wklej listę</button>';
    else if(V.mode==='auto')h+='<div class="n">'+esc(it?it.n:'')+'</div><p class="m">'+(V.scan?'Szukam tańszych zamian. Koszyka nie zmieniam.':'Szukam i dodaję… Zostań na tej stronie.')+'</p><div class="a"><button class="l" data-a="peek">Zasłoń sklep</button><button class="l" data-a="stop">Zatrzymaj</button></div>';
    else if(!V.cards&&!V.busy&&!V.msg&&left()&&!V.started)h+='<p class="m">Zaloguj się w Auchan, zanim zaczniesz. Automat doda całą listę i wybierze tańszy z równorzędnych produktów. Na końcu pokaże, co warto sprawdzić. Zamówienie i płatność robisz Ty.</p><div class="a"><button class="g" data-a="auto">Dodaj automatycznie</button><button class="l" data-a="hand">Wybieram sam</button></div>';
    else if(it){h+='<div class="n">'+esc(it.n)+'</div><p class="m">'+esc(it.l)+'</p>'+(V.note?'<p class="m">'+esc(V.note)+'</p>':'')+'<form class="s"><input type="search" enterkeyhint="search" aria-label="Fraza wyszukiwania" value="'+esc(V.q)+'"><button class="g" type="submit"'+(V.busy?' disabled':'')+'>Szukaj</button></form>';
      if(V.busy)h+='<p class="m">Chwila…</p>';else if(V.cards){if(!V.cards.length)h+='<p class="m">Brak dostępnych wyników. Zmień frazę albo pomiń.</p>';
        h+=V.cards.slice(0,6).map(function(c,i){var n=V.sel===c.id&&V.n?V.n:prop(it,c),top=c.mine||(i===0&&c.hit>=.5&&!c.ps);return '<div class="c'+(top?' t':'')+'">'+(V.swap&&V.swap.id===c.id?'<u>Teraz w koszyku</u>':c.mine?'<u>Twój ostatni wybór</u>':top?'<u>'+(c.sv?'Najtaniej z pasujących':'Najlepsze trafienie')+'</u>':'')+'<span>'+esc(c.n)+'</span><div class="r"><small>'+esc(c.pr?c.pr+' zł':'')+(c.un?'<br>'+esc(c.un):'')+(c.pm?'<br><b>'+esc(c.pm)+'</b>':'')+(c.q?'<br>w koszyku: '+c.q:'')+'</small><button class="l q" data-a="less" data-i="'+c.id+'" aria-label="Mniej">−</button><i>'+n+'</i><button class="l q" data-a="more" data-i="'+c.id+'" aria-label="Więcej">+</button><button class="g" data-a="pick" data-i="'+c.id+'">Dodaj</button></div></div>'}).join('')}
      if(V.swap)h+='<div class="a"><button class="l" data-a="back"'+(V.busy?' disabled':'')+'>Wróć bez zmian</button></div>';else h+='<div class="a"><button class="l" data-a="skip"'+(V.busy?' disabled':'')+'>Pomiń</button><button class="l" data-a="auto"'+(V.busy?' disabled':'')+'>Dalej automatem</button></div>'}
    else h+=summary();
    h+='</div></div>'}
  R.innerHTML='<style>'+CSS+'</style><div class="w">'+h+'</div>';if(sm){var b=R.querySelector('.b');if(b)b.scrollTop=y}}
/* wartość tego, co dodał Planer, z promocjami na kilka sztuk; waga warzyw i mięsa jest przybliżona, stąd „ok.” */
function worth(){var h={},t=0;L.i.forEach(function(x){var r=L.res[x.k];if(!r||gone(r)||!r.pr)return;var z=h[r.id]||(h[r.id]={pr:r.pr,pm:r.pm,n:0});z.n+=Math.min(r.g||0,r.q||0)});for(var k in h)t+=cost(h[k],h[k].n);return t?'ok. '+t.toFixed(2).replace('.',',')+' zł':''}
function cover(it,dn,tot){var sc=V.scan;if(sc){it=sc.it;dn=sc.n;tot=sc.t}var sv=0,C=2*Math.PI*52,l=[];L.i.forEach(function(x){var z=L.res[x.k];if(!z)return;if(!gone(z))sv+=z.sv||0;if(sc){(z.tn||[]).forEach(function(o){if(o.y==='o')l.push(['↓',x.n+': '+o.sv.toFixed(2).replace('.',',')+' zł mniej'])});return}l.push([gone(z)?'–':'✓',gone(z)?x.n+': do wybrania na końcu':z.n])});
  return '<div class="z" role="dialog" aria-modal="true" aria-label="Pracuję w sklepie Auchan"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52"/><circle class="on" cx="60" cy="60" r="52" transform="rotate(-90 60 60)" stroke-dasharray="'+(tot?dn/tot*C:0).toFixed(1)+' '+C.toFixed(1)+'"'+(dn?'':' style="stroke:none"')+'/><text x="60" y="69" text-anchor="middle">'+dn+'/'+tot+'</text></svg><div class="n" role="status">'+esc(it?it.n:'')+'</div><p class="m">'+(V.rest?'Minuta przerwy, żeby nie przeciążać sklepu. Ruszę dalej sam.':sc?(sc.sv>=.5?'Do zyskania: ok. '+sc.sv.toFixed(2).replace('.',',')+' zł':'Szukam tańszych zamian. Koszyka nie zmieniam.'):worth()?'Dodane za '+worth():'Szukam i dodaję do koszyka Auchan')+'</p><ul>'+l.slice(-4).map(function(x){return '<li><b>'+x[0]+'</b><span>'+esc(x[1])+'</span></li>'}).join('')+'</ul><p class="m">Zostaw tę stronę otwartą. Gdy sklep będzie czegoś chciał, odsłonię go.</p><div class="a"><button class="l" data-a="peek">Pokaż sklep</button><button class="l" data-a="stop">Zatrzymaj</button></div></div>'}
function summary(){var A={spr:[],brak:[],ok:[]},sv=0;L.i.forEach(function(x){var z=L.res[x.k];if(z&&!gone(z))sv+=z.sv||0;(gone(z)?A.brak:z.spr||z.s==='mniej'?A.spr:A.ok).push([x,z||{}])});
  var tl=[],tz=[],kwo=function(x){return x.toFixed(2).replace('.',',')};L.i.forEach(function(x,i){((L.res[x.k]||{}).tn||[]).forEach(function(o,j){(o.y==='z'?tz:tl).push([x,o,i,j])})});tl.sort(function(a,b){return b[1].sv-a[1].sv});tz.sort(function(a,b){return b[1].pc-a[1].pc});tz=tz.slice(0,5);
  var ti=function(z){var o=z[1],r=L.res[z[0].k];return '<li><div><b>'+esc(z[0].n)+'</b><small>'+(o.id===r.id&&o.y==='o'?esc(o.n)+': '+o.g+' zamiast '+r.g:o.g+' × '+esc(o.n)+' ('+esc(o.pr)+' zł)')+'<br>'+(o.y==='z'?'Razem '+kwo(o.t)+' zł, o '+o.pc+'% taniej w przeliczeniu · ':'<b>taniej o '+kwo(o.sv)+' zł</b> · ')+esc(o.w)+'</small></div><button class="l" data-a="tan" data-i="'+z[2]+'" data-j="'+z[3]+'">'+(o.y==='z'?'Weź':'Zamień')+'</button></li>'},th=(tl.length?'<h4>Możesz taniej ('+tl.length+') · do '+kwo(L.i.reduce(function(a,x){return a+Math.max.apply(null,[0].concat(tl.filter(function(z){return z[0]===x}).map(function(z){return z[1].sv})))},0))+' zł</h4><ul>'+tl.map(ti).join('')+'</ul>':'')+(tz.length?'<details><summary>Na zapas w dobrej cenie ('+tz.length+')</summary><ul>'+tz.map(ti).join('')+'</ul></details>':'');
  var li=function(z,b){var x=z[0],y=z[1],i=L.i.indexOf(x);return '<li><div><b>'+esc(x.n)+'</b>'+(y.n?'<small>'+esc(y.n)+'<br>w koszyku: '+y.q+(y.pr?' · '+esc(y.pr)+' zł':'')+(y.pm?' · '+esc(y.pm):'')+(y.s==='mniej'?' · mniej niż na liście':'')+(y.spr?' · '+esc(y.spr):'')+'</small>':'<small>'+(y.s==='skip'?'pominięte':y.nd?'sklep nie potwierdził dodania, wybierz jeszcze raz':'nie mam pewnego trafienia')+(x.l?' · '+esc(x.l):'')+'</small>')+(y.al&&y.al.length&&b!=='ok'?'<small>Inne: '+y.al.map(function(q){return esc(q.n)+(q.pr?' ('+esc(q.pr)+' zł)':'')}).join('; ')+'</small>':'')+'</div><button class="l" data-a="swap" data-i="'+i+'">'+(y.n?'Zamień':'Wybierz')+'</button></li>'},
  sec=function(t,l,k){return l.length?'<h4>'+t+' ('+l.length+')</h4><ul>'+l.map(function(z){return li(z,k)}).join('')+'</ul>':''};
  return '<div class="n">Dodane: '+(A.spr.length+A.ok.length)+' z '+L.i.length+(worth()?' · '+worth():'')+'</div><p class="m">'+'Sprawdź koszyk przed zamówieniem.</p>'+(V.note?'<div class="e">'+esc(V.note)+'</div>':'')+'<div class="a" style="margin:0 0 6px"><a class="g" href="/basket">Zobacz koszyk</a></div>'+sec('Zerknij',A.spr,'spr')+sec('Do wybrania',A.brak,'brak')+th+(A.ok.length||A.spr.length?(scn().length?'<div class="a" style="margin:6px 0"><button class="l" data-a="scan">Poszukaj tańszych</button></div>':tl.length?'':'<p class="m">Porównałem ceny w całym koszyku. Nie widzę tańszej zamiany bez utraty jakości.</p>'):'')+(A.ok.length?'<details><summary>Pewne trafienia ('+A.ok.length+')</summary><ul>'+A.ok.map(function(z){return li(z,'ok')}).join('')+'</ul></details>':'')}
R.addEventListener('submit',function(e){e.preventDefault();var v=e.target.querySelector('input').value.trim();if(v)show(v)});
R.addEventListener('click',function(e){var b=e.target.closest('[data-a]');if(!b)return;var a=b.dataset.a,i=b.dataset.i;
  if(a==='open'){V.open=true;draw()}
  else if(a==='min'){V.open=false;draw()}
  else if(a==='paste'){(navigator.clipboard&&navigator.clipboard.readText?navigator.clipboard.readText():Promise.reject()).then(function(t){if(!take(t))V.msg='W schowku nie ma listy z Planera.';draw()}).catch(function(){V.msg='Safari nie dało dostępu do schowka.';draw()})}
  else if(a==='auto'){V.started=true;V.note='';auto()}
  else if(a==='hand'){V.started=true;if(L.res[item()&&item().k])next();show()}
  else if(a==='peek'){V.peek=!V.peek;V.open=true;draw()}
  else if(a==='stop'&&V.scan)endScan('')
  else if(a==='stop'){var sm=++run;delete L.go;save();V.mode='';V.msg='';V.busy=false;V.cards=null;V.started=true;draw();wait(1300).then(function(){if(sm===run)show()})}
  else if(a==='pick')pick(i)
  else if(a==='less'||a==='more'){var c=V.cards.filter(function(x){return x.id===i})[0],n=V.sel===i&&V.n?V.n:prop(item(),c);V.sel=i;V.n=Math.min(30,Math.max(1,n+(a==='more'?1:-1)));draw()}
  else if(a==='skip'){V.swap=null;L.res[item().k]={s:'skip'};if(next())show();else{V.cards=null;save();draw()}}
  else if(a==='swap'){var si=L.i[+i],sr=L.res[si.k]||{};V.swap={k:si.k,id:sr.id||'',g:sr.o!=null?sr.o:sr.g||0,n:sr.n||''};V.note='';L.at=+i;save();V.started=true;show()}
  else if(a==='scan'){V.started=true;scan()}
  else if(a==='tan')take1(+i,+b.dataset.j);
  else if(a==='back'){run++;V.swap=null;V.busy=false;V.cards=null;L.at=L.i.length;save();draw()}
});
host.addEventListener('planer-open',function(){take(location.hash);V.open=true;draw()});
window.addEventListener('hashchange',function(){if(take(location.hash)){V.started=false;V.cards=null;run++;V.busy=false;V.mode='';V.msg='';draw()}});
draw();
})();
