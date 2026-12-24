// ==UserScript==
// @name         Planer → koszyk Auchan
// @description  Przenosi listę zakupów z Planera do koszyka na zakupy.auchan.pl. Nie zamawia, nie płaci, nie omija zabezpieczeń.
// @version      0.3.0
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
var KL='planer.lista',KW='planer.wybory',D={jajka:'jaja z wolnego wybiegu',filet:'filet z piersi kurczaka',ogorek:'ogórek długi',ser_zolty:'ser gouda',mleko_owsiane:'napój owsiany',fasola:'fasola czerwona',wanilia:'cukier waniliowy',makaron_uszka:'makaron uszka'};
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
async function gather(first){var m={},out=[],add=function(l){l.forEach(function(c){if(!m[c.id]){m[c.id]=1;out.push(c)}})};add(first);for(var i=0;i<4&&out.length<16;i++){V.beat=Date.now();var b=window.scrollY;window.scrollTo(0,b+Math.round(window.innerHeight*.75));await wait(280);add(cards());if(window.scrollY===b)break}window.scrollTo(0,0);await wait(120);return out}
async function reach(c){if(find(c.id))return true;window.scrollTo(0,c.y||0);return !!await until(function(){return find(c.id)},2500)}
async function search(q){
  var nq=nrm(q),prev=cards().map(function(c){return c.id}).join();if(curQ()===nq&&prev)return cards();
  var inp=await until(sinput,9000);if(!inp)throw 'blok';
  var set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;inp.focus({preventScroll:true});set.call(inp,q);inp.dispatchEvent(new Event('input',{bubbles:true}));await wait(250);
  var b=[].filter.call(sbox().querySelectorAll('button'),function(x){return /^Wyszukaj/i.test(lab(x))})[0]||sbox().querySelector('button[type=submit]');if(b)b.click();
  if(!await until(function(){return curQ()===nq},6000)){if(!sinput())throw 'blok';if(V.mode==='auto')L.go=Date.now();save();location.assign('/search?q='+encodeURIComponent(q));await wait(20000);throw 'blok'}
  var t0=Date.now(),last='',since=0;
  var r=await until(function(){var c=cards(),k=c.map(function(x){return x.id}).join();if(k!==last){last=k;since=Date.now();return null}if(!k)return Date.now()-t0>5000?[]:null;if(k===prev&&Date.now()-t0<2500)return null;return Date.now()-since>450?c:null},12000);
  if(!r&&!sinput())throw 'blok';try{inp.blur()}catch(e){}return r||[]}
function decB(c){return btns(c).filter(function(x){return /^(Zmniejsz|Usuń)/i.test(lab(x))})[0]||null}
async function drop(id,goal){var my=run,c=find(id);if(!c)return -1;var q=qty(c),g=0;while(my===run&&q>goal&&g++<40){c=find(id);var b=c&&decB(c);if(!b)break;b.click();var was=q,nq=await until(function(){var x=find(id);if(!x)return null;var v=qty(x);return v<was?{v:v}:null},8000);if(!nq)break;q=nq.v;await wait(350)}return q}
/* dokłada do docelowej ilości i sprawdza stan koszyka na karcie po każdym kliknięciu */
async function put(id,goal){var my=run,c=find(id);if(!c)return 0;var q=qty(c),guard=0;while(my===run&&q<goal&&guard++<40){c=find(id);if(!c)break;var b=q>0?incB(c):addB(c);if(!b)break;b.click();var was=q,nq=await until(function(){var x=find(id),v=x?qty(x):0;return v>was?v:null},8000);if(!nq)break;q=nq;V.beat=Date.now();await wait(350)}return q}
/* ---- dopasowanie ---- */
function size(n){var s=nrm(n).replace(/,/g,'.'),m=/(\d+)\s*x\s*(\d+(?:\.\d+)?)\s*(kg|g|ml|l)\b/.exec(s),f=1,a;if(m){f=+m[1];a=[0,m[2],m[3]]}else{var re=/(\d+(?:\.\d+)?)\s*(kg|g|ml|l|sztuk\w*|szt)\b/g,x;while((x=re.exec(s)))a=x;if(!a)return null}
  var v=f*parseFloat(a[1]);return a[2]==='kg'?{v:v*1000,u:'g'}:a[2]==='l'?{v:v*1000,u:'ml'}:/^szt/.test(a[2])?{v:v,u:'szt.'}:{v:v,u:a[2]}}
/* warzywa i owoce liczone w sztukach, sprzedawane na wagę: typowa waga sztuki w gramach */
var WG=[[/^cebul/,110],[/^szalot/,30],[/^march/,90],[/^jabl/,180],[/^grusz/,180],[/^cytryn/,110],[/^limon/,70],[/^pomaran/,200],[/^mandaryn/,80],[/^banan/,170],[/^por$|^pory/,250],[/^batat/,300],[/^ogor/,250],[/^granat/,350],[/^pietruszk/,90],[/^chili/,15],[/^pak/,250],[/^ziemn/,120],[/^papryk/,200],[/^pomidor/,120],[/^burak/,150],[/^awokad/,200],[/^salat/,400],[/^mango/,350],[/^kiwi/,90],[/^baklaz/,300],[/^cukini/,300]];
function piece(it){return it.u==='szt.'&&/^\d+([.,]\d+)? szt\.?($| )/.test(it.l)}
function wg(it){var n=nrm(it.n),f=WG.filter(function(w){return w[0].test(n)})[0];return f?f[1]:0}
function mass(u){return u==='g'||u==='ml'}
/* ile gramów, mililitrów albo sztuk trzeba, w jednostce tego produktu; 0 = nie wiadomo */
function want(it,z){if(!z||!(it.need>0))return 0;if(z.u===it.u||(mass(z.u)&&mass(it.u)))return it.need;if(piece(it)&&mass(z.u))return it.need*wg(it);return 0}
function packs(it,c){var w=W[it.k],z=size(c.n),t=want(it,z);if(w&&w.id===c.id&&w.r&&it.need>0)return cl(it.need*w.r);if(t)return cl(t/z.v);if(piece(it)&&z&&mass(z.u)||bag(it,c))return 1;return it.p}
/* ile zaproponować w panelu: to, czego jeszcze brakuje w koszyku */
function prop(it,c){var g=packs(it,c);return V.swap&&V.swap.k===it.k?g:Math.max(1,g-Math.max(0,(c.q||0)-taken(c.id,it)))}
/* sztuki tego produktu, które już poszły na poczet innych pozycji listy */
function taken(id,it){var n=0;L.i.forEach(function(x){var z=L.res[x.k];if(x!==it&&z&&z.id===id)n+=z.g||0});return n}
/* w sztukach, a w nazwie tylko „siatka”, „tacka”: nie wiadomo, ile w środku */
function bag(it,c){return piece(it)&&!size(c.n)&&/siatk|opakow|tack|work|worecz|paczk/.test(nrm(c.n))}
function cl(x){return Math.min(30,Math.max(1,Math.ceil(x-0.1)))}
function words(s){return nrm(s).split(/[^a-z0-9]+/).filter(function(w){return (w.length>2||/^\d\d$/.test(w))&&!/^(dla|typu|oraz|bez|lub)$/.test(w)})}
/* „Czosnek” to nie „Czosnek granulowany”: takie trafienia nigdy nie idą automatem */
var PRZ=/^(prazon|granul|susz|marynow|mroz|chips|sos$|przypraw|smak|napoj|prosz|krem(y|u)?$|zup|baton|ciast|herbat|sok$|konserw|kiszon|pasteryz|wedzon|sterylizow|karm|szampon|plyn|przecier|konfitur|dzem|deser|danie|salatk)/;
/* inna postać tego samego: nie zamieniam na nią sam, nawet gdy tańsza */
var FORM=/^(lekk|tart|wiork|instant|laktoz|sztuczn|platk|slupk|pepper|bukiet|mieszank|zestaw|bezglut|kostk|topion|light|bezlakt|wegan|roslin|mini|smazon|pieczon|panier|mielon|pikant|trufl|wanil|czekol|truskaw|malin|kokos|orzech|miod|ziol|czosn|chrupi|odtluszcz|slodzon|serow|kanapk|drob|bez$|dziec|junior|klarow|owsian|migdal|sojow|zageszcz|skonden|kozi|puder|trzcin|jasmin|basmat|brazow|dzik|razow|pelnozi|orkisz|zytni|bialko|grill|marmol)/;
/* zasady jakości: no = nigdy automatem, yes = szukaj najpierw wśród tych */
var QR=[{t:/^jaj/,no:/sciolk|klatk/,yes:/wolnego wybiegu|wolnym wybiegu|ekolog|\bbio\b/},{t:/kurcza|podudzi|udk/,no:/\bmap\b|\bluz/,yes:/grzed|zagrod|bez antybiotyk/}],NOQ=/seropodob|czekoladopodob|masloplod|miks tluszcz|mix tluszcz|produkt do smarow|o smaku|imitacj|wyrob garmaz/;
function rule(it){var n=nrm(it.n);return QR.filter(function(x){return x.t.test(n)||x.t.test(n.split(' ').pop())})[0]}
function pct(s){var m=/(\d+(?:[.,]\d+)?) ?%/.exec(s);return m?parseFloat(m[1].replace(',','.')):null}
function score(q,it,c,ix){var a=words(q),b=words(c.n),md=function(w){var k=/^\d/.test(w)?w:w.slice(0,Math.max(4,w.length-2));return function(x){return x.indexOf(k)===0&&(w.length>4||x.length<=w.length+2)&&(!/ow(y|a|e|ego|ej|ych)$/.test(x)||/ow/.test(w))}},mt=function(w){return b.some(md(w))},hit=a.filter(mt).length/(a.length||1),s=hit*3-ix*.06,nn=nrm(c.n);
  if(a[0]&&b[0]&&b[0].indexOf(a[0].slice(0,4))===0)s+=.5;var z=size(c.n);if(z&&it.pk&&(z.u===it.u||mass(z.u)&&mass(it.u)))s+=.6*Math.min(z.v,it.pk)/Math.max(z.v,it.pk);if(/^bio\b| bio /.test(nn))s-=.3;
  var ps=b.some(function(x){return PRZ.test(x)&&!(/^prazon/.test(x)&&/orze|pistacj|migdal|nerkow/.test(nrm(it.n)))&&!(/^konserw/.test(x)&&/puszk/.test(nrm(it.n)))&&!a.some(function(w){return w.slice(0,4)===x.slice(0,4)})})||c.mr&&!/mroz/.test(nrm(it.n)),p0=pct(it.n),p1=pct(c.n),ru=rule(it);if(p0!=null&&p1!=null&&p0!==p1)ps=true;
  var bf=words(nn.split(/ (?:z|ze|w|o|na bazie|do) /)[0]);if(a[0]&&mt(a[0])&&!bf.some(md(a[0])))ps=true; /* „Serek ze szczypiorkiem” to nie szczypiorek */
  var fr=it.c==='warz'||/swiez/.test(nrm(it.n)),fg=/warzywa|owoce|swiez|na wage|pewni dobrego|grzyb|pecz|donicz|ziola|sztuka$|\d szt/.test(nn);if((fr||it.u==='pęcz.')&&z&&mass(z.u)&&z.v<=(fr?50:20)&&!fg)ps=true;if(NOQ.test(nn)||ru&&ru.no.test(nn))ps=true;if(ps)s-=1;
  return {s:s,hit:hit,ms:a.filter(function(w){return !mt(w)}),bo:/^bio\b| bio /.test(nn),ps:ps,hd:!!a[0]&&mt(a[0]),gd:!!(ru?ru.yes.test(nn):it.c==='warz'&&fg),nf:it.c==='warz'&&!fg,fm:(it.c==='dom'?[]:b).filter(function(x){return FORM.test(x)&&!a.some(function(w){return w.slice(0,4)===x.slice(0,4)})}).map(function(x){return x.slice(0,5)}).concat(/^smietan[aey]?$/.test(a[0]||'')&&b.some(function(x){return /^smietank/.test(x)})?['smietanka']:[]),hf:!!a[0]&&!!b[0]&&md(a[0])(b[0]),ly:+((/(\d) ?-?warstw/.exec(nn)||[])[1]||0)}}
function zl(s){return s?parseFloat(s.replace(/\s/g,'').replace(',','.')):0}
function rank(it,q,cs){var w=W[it.k];cs=cs.map(function(c,i){var r=score(q,it,c,i);for(var k in r)c[k]=r[k];c.s-=.7*Math.min(2,c.fm.length);c.mine=!!(w&&w.id===c.id);if(c.mine)c.s+=10;c.kp=packs(it,c);c.ct=zl(c.pr)*c.kp;return c}).filter(function(c){return c.ok}).sort(function(a,b){return b.s-a.s});
  /* najtańszy koszt całej potrzeby wśród równorzędnych: te same słowa, ta sama postać, spełnione zasady jakości, bez BIO, chyba że wyjdzie najtaniej */
  if(cs[0]&&cs[0].mine)return cs;var top=cs.filter(function(c){return !c.ps})[0];if(!top)return cs;var eq=cs.filter(function(c){return !c.ps&&c.ct>0&&c.hit>=top.hit-.01&&c.fm.every(function(f){return top.fm.indexOf(f)>=0})&&(!top.ly||c.ly>=top.ly)}),gd=eq.filter(function(c){return c.gd});if(gd.length)eq=gd;if(!eq.length)return cs;
  /* mięso i wędliny: podejrzanie tanie zwykle znaczy gorszy skład, więc nie schodzę poniżej 58% środkowej ceny */
  if(/^(mieso|got)$/.test(it.c)){var up=function(c){var z=size(c.n);return z?zl(c.pr)/z.v:c.ct},pc=eq.map(up).sort(function(a,b){return a-b}),md0=pc[pc.length>>1],e2=eq.filter(function(c){return up(c)>=md0*.58});if(e2.length)eq=e2}
  var mn=Math.min.apply(null,eq.map(function(c){return c.ct})),un=function(c){var z=size(c.n);return z?zl(c.pr)/z.v:c.ct},near=eq.filter(function(c){return c.ct<=mn*1.05}).sort(function(a,b){return un(a)-un(b)}),b=near[0];b.best=true;b.lone=eq.every(function(c){return c.bo})&&b.bo;b.chp=/^(mieso|got)$/.test(it.c)&&b!==top&&b.ct<top.ct*.7;if(b!==top){if(top.ct>b.ct+.005&&(!gd.length||top.gd))b.sv=Math.round((top.ct-b.ct)*100)/100;cs=[b].concat(cs.filter(function(c){return c!==b}))}return cs}
/* brakujące słowo może być tylko określeniem; gdy zmienia rodzaj (owsiane, sojowe, migdałowa, lasagne), to inny produkt */
var SOFT=/^(korzen|mrozon|luskan|niesol|swiez|zwykl|kidney|kartonik|rybki|dymk)/;
/* 2 = pewne, 1 = dodaję i proszę o sprawdzenie, 0 = nie dodaję */
function sure(it,c){if(!c)return 0;if(c.mine)return 2;if(c.ps||rule(it)&&!c.gd)return 0;var z=size(c.n);if(c.nf)return c.hf&&c.hit>=.99?1:0;if(c.hit>=.99)return c.fm.length||bag(it,c)||c.lone||c.chp?1:/puszk/.test(nrm(it.n))&&!/puszk|konserw|zalew/.test(nrm(c.n))?1:piece(it)&&z&&mass(z.u)&&!wg(it)?1:2;return c.hd&&c.hit>=.5&&c.ms.every(function(w){return SOFT.test(w)})?1:0}
function why(it,c){var z=size(c.n);return c.hit<.99?'nazwa pasuje tylko częściowo':c.nf?'sprawdź, czy świeże':c.fm.length?'sprawdź rodzaj':c.lone?'widzę tylko BIO':c.chp?'dużo tańszy, zerknij na skład':bag(it,c)?'sprawdź ilość':/puszk/.test(nrm(it.n))&&!/puszk|konserw|zalew/.test(nrm(c.n))?'sprawdź, czy z puszki':piece(it)&&z&&mass(z.u)&&!wg(it)?'sprawdź ilość':''}
function phrase(it){return (W[it.k]&&W[it.k].q)||D[it.k.replace(/^p_/,'')]||it.n.replace(/\(.*?\)/g,' ').split('/')[0].replace(/ (śwież\S*|suszon\S* na wagę|z puszki|w kartoniku|w plastrach)(?= |$)/gi,' ').replace(/\s+/g,' ').trim()}
/* ---- przebieg ---- */
function item(){return L&&L.i[L.at]}
function left(){return L?L.i.filter(function(x){return !L.res[x.k]}).length:0}
function gone(r){return !r||r.s==='skip'||r.s==='brak'}
function next(){var i=L.at;for(var n=1;n<=L.i.length;n++){var j=(i+n)%L.i.length;if(!L.res[L.i[j].k]){L.at=j;save();return true}}L.at=L.i.length;save();return false}
function fail(e){V.busy=false;V.mode='';V.msg=e==='blok'?'Nie widzę wyszukiwarki Auchan. Jeśli sklep prosi o potwierdzenie albo logowanie, zrób to i dotknij „Szukaj”.':'Coś poszło nie tak. Dotknij „Szukaj”, żeby spróbować ponownie.';draw()}
async function show(q){var it=item();if(!it){draw();return}var my=++run;V.q=q||phrase(it);V.cards=null;V.busy=true;V.msg='';V.n=0;V.sel='';draw();
  try{var c=await gather(await search(V.q));if(my!==run)return;V.cards=rank(it,V.q,c);V.busy=false;draw()}catch(e){if(my===run)fail(e)}}
function alts(cs,c){return cs.filter(function(x){return x.id!==c.id&&!x.ps&&x.hit>=.5}).slice(0,3).map(function(x){return {n:x.n,pr:x.pr}})}
function done(it,c,q,goal,g,x){L.res[it.k]=Object.assign({g:g,s:q>=goal?'ok':'mniej',id:c.id,n:c.n,q:q,pr:c.pr,pm:c.pm||'',sv:c.sv||0},x||{});save()}
async function pick(id){var it=item(),c=(V.cards||[]).filter(function(x){return x.id===id})[0];if(!it||!c||V.busy)return;var n=V.sel===id&&V.n?V.n:prop(it,c),my=++run,old=V.swap&&V.swap.k===it.k&&V.swap.id?V.swap:null;V.busy=true;V.msg='';draw();
  await reach(c);var b0=find(id)?qty(find(id)):c.q;if(old&&old.id===id)b0=Math.max(0,b0-old.g);var q;if(old&&old.id===id&&b0+n<qty(find(id)||document.body))q=await drop(id,b0+n);else q=await put(id,b0+n);if(my!==run)return;if(q<b0+n&&q<=b0){V.busy=false;V.msg=login()?'Auchan pyta o adres lub logowanie. Zaloguj się, potem dotknij „Szukaj”.':'Auchan nie potwierdził dodania. Sprawdź koszyk i spróbuj jeszcze raz.';draw();return}
  var nt='';if(old&&old.id!==id){var oc=(V.cards||[]).filter(function(x){return x.id===old.id})[0],lf=-1;if(oc&&await reach(oc)){var oq=qty(find(old.id));lf=await drop(old.id,Math.max(0,oq-old.g));if(lf>Math.max(0,oq-old.g))lf=-1}if(my!==run)return;if(lf<0)nt='Nowy produkt dodany. Usuń w koszyku poprzedni: '+old.n+'.'}
  V.busy=false;V.swap=null;V.note=nt;W[it.k]={id:c.id,n:c.n};if(it.need>0&&piece(it))W[it.k].r=n/it.need;if(nrm(V.q)!==nrm(it.n))W[it.k].q=V.q;ls.set(KW,W);done(it,c,q,b0+n,n,{o:n});if(!old&&next())show();else{L.at=L.i.length;save();V.cards=null;draw()}}
async function auto(){if(V.busy)return;delete L.go;V.beat=Date.now();var my=++run,todo=L.i.filter(function(x){return !L.res[x.k]||L.res[x.k].s==='brak'});V.mode='auto';V.busy=true;V.msg='';V.note='';V.swap=null;
  try{for(var t=0;t<todo.length;t++){var it=todo[t];L.at=L.i.indexOf(it);save();V.q=phrase(it);V.cards=null;V.beat=Date.now();draw();var cs=rank(it,V.q,await gather(await search(V.q)));if(my!==run)return;var c=cs[0];
    /* pełna nazwa nic nie dała: próbuję krócej, ale oceniam nadal według pełnej */
    if(!sure(it,c)){var a=words(V.q),q2=a.length>2?a.slice(0,2).join(' '):a.length>1?a[0]:'';if(q2){var full=V.q,c2=rank(it,full,await gather(await search(q2)));if(my!==run)return;if(sure(it,c2[0])>0||!cs.length){cs=c2;c=cs[0]}}}
    var lv=sure(it,c);if(!lv){L.res[it.k]={s:'brak',al:alts(cs,{id:''})};save();continue}
    var g=packs(it,c),w0=taken(c.id,it);await reach(c);var q0=find(c.id)?qty(find(c.id)):0,q=await put(c.id,w0+g);if(my!==run)return;
    if(q<1){if(login()||t===0||V.miss){V.mode='';V.busy=false;V.cards=cs;V.miss=0;V.msg=login()?'Auchan pyta o adres lub logowanie. Zaloguj się i uruchom automat ponownie.':'Auchan nie potwierdził dodania. Zatrzymałem automat.';draw();return}V.miss=1;L.res[it.k]={s:'brak',al:alts(cs,{id:''})};save();continue}
    V.miss=0;done(it,c,q,w0+g,g,{o:Math.max(0,Math.min(g,q-q0)),al:alts(cs,c),spr:lv<2?why(it,c):''});await wait(700+Math.random()*600)}}
  catch(e){if(my===run){if(e==='blok')pause();else fail(e)}return}
  if(my!==run)return;V.mode='';V.busy=false;V.cards=null;L.at=L.i.length;save();draw()}
/* ---- człowiek potrzebny ---- */
/* Czy sklep pokazuje sprawdzenie „jesteś człowiekiem”. Skrypt go nie dotyka: odsłania stronę i czeka. */
function big(e){var b=e.getBoundingClientRect();return b.width>=200&&b.height>=90&&b.bottom>0&&b.top<window.innerHeight&&getComputedStyle(e).visibility!=='hidden'}
function human(){var T=/potwierd[zź], że jesteś człowiekiem|nie jestem robotem|jesteś robotem|verify you are human|human verification/i;if(T.test(document.title))return true;
  return [].some.call(document.querySelectorAll('iframe[src*="captcha"],iframe[src*="challenge"],iframe[title*="captcha" i],[id*="captcha" i],[class*="captcha" i]'),big)||[].some.call(document.querySelectorAll('h1,h2,[role=dialog],dialog'),function(e){return T.test(txt(e).slice(0,600))&&e.getBoundingClientRect().height>0})}
/* pasek staje po tej stronie ekranu, gdzie nie zasłania sprawdzenia */
function side(){var T=/potwierd|człowiek|robot|human|captcha/i,l=[].filter.call(document.querySelectorAll('iframe[src*="captcha"],iframe[src*="challenge"],iframe[title*="captcha" i],[id*="captcha" i],[class*="captcha" i]'),big);if(!l.length)l=[].filter.call(document.querySelectorAll('h1,h2,button,iframe'),function(e){return !sinput()||T.test(txt(e))});
  var up=0,dn=0,H=window.innerHeight;l.forEach(function(e){var b=e.getBoundingClientRect();if(!b.height)return;up+=Math.max(0,Math.min(b.bottom,190)-Math.max(b.top,0));dn+=Math.max(0,Math.min(b.bottom,H)-Math.max(b.top,H-190))});return up>dn?'bt':'tp'}
function pause(){run++;V.busy=false;V.cards=null;V.msg='';V.mode='czeka';V.open=true;V.started=true;L.go=Date.now();save();draw()}
var bad=0,calm=0;
setInterval(function(){if(V.mode==='auto'){bad=human()?bad+2:sinput()?0:bad+1;if(bad>=5||human()&&bad>=2){bad=0;calm=0;pause()}
    /* bezpiecznik: bez postępu nie trzymam nikogo przed zasłoną */
    else if(Date.now()-V.beat>30000){run++;V.busy=false;V.mode='';V.cards=null;V.msg='Automat stanął. Zobacz, co pokazuje sklep, i dotknij „Dalej automatem”.';draw()}}
  else if(V.mode==='czeka'){var sd=side();if(sd!==V.side)draw();calm=!human()&&sinput()&&document.readyState==='complete'?calm+1:0;if(calm>=3){calm=0;V.mode='';auto()}}},500);
if(L&&L.go&&Date.now()-L.go<9e5&&left()){V.mode='czeka';V.open=true;V.started=true}
/* ---- wygląd ---- */
var host=document.createElement('div');host.id='planer-auchan';host.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:2147483647;pointer-events:none';document.documentElement.appendChild(host);var R=host.attachShadow({mode:'open'});
var CSS=':host{all:initial}*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}.w{font:16px/1.4 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;color:#14211b;pointer-events:none;display:flex;justify-content:center;padding:0 8px calc(env(safe-area-inset-bottom,0px) + 8px)}.p,.f{pointer-events:auto}.f{border:0;border-radius:999px;background:#17734f;color:#fff;font:600 15px/1 inherit;font-family:inherit;padding:14px 18px;box-shadow:0 6px 20px rgba(0,0,0,.3)}.p{width:min(460px,100%);max-height:62vh;display:flex;flex-direction:column;background:#f6f8f5;border-radius:24px;box-shadow:0 10px 40px rgba(0,0,0,.35);overflow:hidden}.h{display:flex;align-items:center;gap:8px;padding:12px 14px 6px}.h b{flex:1;font-size:15px}.b{overflow:auto;-webkit-overflow-scrolling:touch;padding:0 14px 12px}button{font:inherit;color:inherit;cursor:pointer}.x{width:44px;height:44px;border:0;border-radius:50%;background:rgba(20,33,27,.08);font-size:18px;flex:none}.n{font-size:20px;font-weight:700;letter-spacing:-.01em;margin:2px 0 0}.m{color:#55655c;font-size:14px;margin:2px 0 8px}.s{display:flex;gap:8px;margin:0 0 8px}.s input{flex:1;min-width:0;font:inherit;padding:10px 12px;border-radius:12px;border:1px solid #d3dbd4;background:#fff;color:inherit}.g{border:0;border-radius:12px;background:#17734f;color:#fff;font-weight:600;padding:10px 14px;min-height:44px}.l{border:0;border-radius:12px;background:rgba(20,33,27,.08);font-weight:600;padding:10px 14px;min-height:44px}.c{background:#fff;border:1px solid #dfe5df;border-radius:16px;padding:10px 12px;margin:0 0 8px}.c.t{border:2px solid #17734f}.c u{text-decoration:none;font-size:12px;font-weight:700;color:#17734f;display:block}.c span{display:block;font-weight:600;line-height:1.3}.r{display:flex;align-items:center;gap:6px;margin-top:6px}.r small{flex:1;color:#55655c;font-size:13.5px;line-height:1.3}.r .q{width:44px;padding:0}.r i{font-style:normal;min-width:24px;text-align:center;font-weight:600}.e{background:#fdecd8;color:#7a3e06;border-radius:12px;padding:10px 12px;margin:0 0 8px;font-size:14.5px}.a{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 0}.a button,.a a{flex:1 1 40%;text-align:center;text-decoration:none}.bar{height:4px;border-radius:2px;background:rgba(20,33,27,.1);margin:0 14px 8px;overflow:hidden}.bar i{display:block;height:100%;background:#17734f}ul{margin:0;padding:0;list-style:none}li{padding:8px 0;border-top:1px solid #dfe5df;font-size:14.5px}li small{display:block;color:#55655c}li{display:flex;gap:10px;align-items:center}li div{flex:1;min-width:0}h4{margin:14px 0 2px;font-size:14px}summary{min-height:44px;display:flex;align-items:center;font-weight:600;color:#17734f}button:disabled{opacity:.45}.tp,.bt{position:fixed;left:8px;right:8px;width:auto;max-width:460px;margin:0 auto;padding:10px}.tp{top:calc(env(safe-area-inset-top,0px) + 8px)}.bt{bottom:calc(env(safe-area-inset-bottom,0px) + 8px)}.tp .e,.bt .e{margin:0 0 8px}.tp .h,.bt .h{padding:0 4px 6px}.z{pointer-events:auto;position:fixed;inset:0;background:#eef2ed;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;padding:calc(env(safe-area-inset-top,0px) + 20px) 24px calc(env(safe-area-inset-bottom,0px) + 20px);text-align:center;touch-action:none}.z svg{width:168px;height:168px;margin:0 0 10px}.z svg circle{fill:none;stroke-width:9;stroke:rgba(20,33,27,.1)}.z svg .on{stroke:#17734f;stroke-linecap:round}.z svg text{font:700 26px -apple-system,system-ui,sans-serif;fill:currentColor}.z .n{font-size:24px}.z .m{font-size:15px;max-width:320px}.z ul{width:min(340px,100%);text-align:left;margin:10px 0 0;min-height:132px}.z li{border:0;padding:5px 0;color:#55655c;font-size:14.5px;gap:8px}.z li b{flex:none;color:#17734f;width:18px}.z li span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.z .a{width:min(340px,100%);margin-top:14px}@media(prefers-color-scheme:dark){.z{background:#101613}.z svg circle{stroke:rgba(255,255,255,.12)}.z svg .on{stroke:#4cc38a}.z li{color:#a3b1a8}.z li b{color:#6fd6a4}.w{color:#e9efea}.p{background:#161d19}.c,.s input{background:#202924;border-color:#33403a}.c.t{border-color:#4cc38a}.c u{color:#6fd6a4}.m,.r small,li small{color:#a3b1a8}.x,.l{background:rgba(255,255,255,.12)}li{border-color:#33403a}summary{color:#6fd6a4}.e{background:#4a2d10;color:#ffd9ad}}';
function draw(){var h,it=item(),tot=L?L.i.length:0,dn=L?Object.keys(L.res).length:0,y=(R.querySelector('.b')||{}).scrollTop||0,sm=draw.k===(it&&it.k)+V.busy;draw.k=(it&&it.k)+V.busy;
  if(V.mode==='auto'&&!V.peek){R.innerHTML='<style>'+CSS+'</style><div class="w">'+cover(it,dn,tot)+'</div>';return}
  if(V.mode==='czeka'){V.side=side();R.innerHTML='<style>'+CSS+'</style><div class="w"><div class="p '+V.side+'"><div class="h"><b>Z Planera: '+dn+' z '+tot+'</b></div><div class="e" role="status">Jeśli Auchan prosi o potwierdzenie albo logowanie, zrób to na stronie. Potem ruszę dalej sam.</div><button class="l" data-a="stop">Zatrzymaj automat</button></div></div>';return}
  if(!V.open){h='<button class="f" data-a="open">Planer'+(L?' '+dn+'/'+tot:'')+'</button>'}
  else{h='<div class="p" role="region" aria-label="Planer"><div class="h"><b>'+(L?'Z Planera: '+dn+' z '+tot:'Planer')+'</b><button class="x" data-a="min" aria-label="Zwiń">⌄</button></div>'+(L?'<div class="bar"><i style="width:'+(tot?dn/tot*100:0)+'%"></i></div>':'')+'<div class="b">'+(V.msg?'<div class="e" role="status">'+esc(V.msg)+'</div>':'');
    if(!L)h+='<p class="m">Nie mam jeszcze listy. Otwórz Auchan przyciskiem w Planerze albo wklej listę, którą Planer skopiował.</p><button class="g" data-a="paste">Wklej listę</button>';
    else if(V.mode==='auto')h+='<div class="n">'+esc(it?it.n:'')+'</div><p class="m">Szukam i dodaję… Zostań na tej stronie.</p><div class="a"><button class="l" data-a="peek">Zasłoń sklep</button><button class="l" data-a="stop">Zatrzymaj</button></div>';
    else if(!V.cards&&!V.busy&&!V.msg&&left()&&!V.started)h+='<p class="m">Zaloguj się w Auchan, zanim zaczniesz. Automat doda całą listę i wybierze tańszy z równorzędnych produktów. Na końcu pokaże, co warto sprawdzić. Zamówienie i płatność robisz Ty.</p><div class="a"><button class="g" data-a="auto">Dodaj automatycznie</button><button class="l" data-a="hand">Wybieram sam</button></div>';
    else if(it){h+='<div class="n">'+esc(it.n)+'</div><p class="m">'+esc(it.l)+'</p>'+(V.note?'<p class="m">'+esc(V.note)+'</p>':'')+'<form class="s"><input type="search" enterkeyhint="search" aria-label="Fraza wyszukiwania" value="'+esc(V.q)+'"><button class="g" type="submit"'+(V.busy?' disabled':'')+'>Szukaj</button></form>';
      if(V.busy)h+='<p class="m">Chwila…</p>';else if(V.cards){if(!V.cards.length)h+='<p class="m">Brak dostępnych wyników. Zmień frazę albo pomiń.</p>';
        h+=V.cards.slice(0,6).map(function(c,i){var n=V.sel===c.id&&V.n?V.n:prop(it,c),top=c.mine||(i===0&&c.hit>=.5&&!c.ps);return '<div class="c'+(top?' t':'')+'">'+(V.swap&&V.swap.id===c.id?'<u>Teraz w koszyku</u>':c.mine?'<u>Twój ostatni wybór</u>':top?'<u>'+(c.sv?'Taniej o '+c.sv.toFixed(2).replace('.',',')+' zł przy tej potrzebie':'Najlepsze trafienie')+'</u>':'')+'<span>'+esc(c.n)+'</span><div class="r"><small>'+esc(c.pr?c.pr+' zł':'')+(c.un?'<br>'+esc(c.un):'')+(c.pm?'<br><b>'+esc(c.pm)+'</b>':'')+(c.q?'<br>w koszyku: '+c.q:'')+'</small><button class="l q" data-a="less" data-i="'+c.id+'" aria-label="Mniej">−</button><i>'+n+'</i><button class="l q" data-a="more" data-i="'+c.id+'" aria-label="Więcej">+</button><button class="g" data-a="pick" data-i="'+c.id+'">Dodaj</button></div></div>'}).join('')}
      if(V.swap)h+='<div class="a"><button class="l" data-a="back"'+(V.busy?' disabled':'')+'>Wróć bez zmian</button></div>';else h+='<div class="a"><button class="l" data-a="skip"'+(V.busy?' disabled':'')+'>Pomiń</button><button class="l" data-a="auto"'+(V.busy?' disabled':'')+'>Dalej automatem</button></div>'}
    else h+=summary();
    h+='</div></div>'}
  R.innerHTML='<style>'+CSS+'</style><div class="w">'+h+'</div>';if(sm){var b=R.querySelector('.b');if(b)b.scrollTop=y}}
function cover(it,dn,tot){var sv=0,C=2*Math.PI*52,l=[];L.i.forEach(function(x){var z=L.res[x.k];if(!z)return;if(!gone(z))sv+=z.sv||0;l.push([gone(z)?'–':'✓',gone(z)?x.n+': do wybrania na końcu':z.n])});
  return '<div class="z" role="dialog" aria-modal="true" aria-label="Dodaję zakupy do koszyka"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52"/><circle class="on" cx="60" cy="60" r="52" transform="rotate(-90 60 60)" stroke-dasharray="'+(tot?dn/tot*C:0).toFixed(1)+' '+C.toFixed(1)+'"'+(dn?'':' style="stroke:none"')+'/><text x="60" y="69" text-anchor="middle">'+dn+'/'+tot+'</text></svg><div class="n" role="status">'+esc(it?it.n:'')+'</div><p class="m">'+(sv>=1?'Tańsze odpowiedniki: ok. '+sv.toFixed(2).replace('.',',')+' zł mniej':'Szukam i dodaję do koszyka Auchan')+'</p><ul>'+l.slice(-4).map(function(x){return '<li><b>'+x[0]+'</b><span>'+esc(x[1])+'</span></li>'}).join('')+'</ul><p class="m">Zostaw tę stronę otwartą. Gdy sklep będzie czegoś chciał, odsłonię go.</p><div class="a"><button class="l" data-a="peek">Pokaż sklep</button><button class="l" data-a="stop">Zatrzymaj</button></div></div>'}
function summary(){var A={spr:[],brak:[],ok:[]},sv=0;L.i.forEach(function(x){var z=L.res[x.k];if(z&&!gone(z))sv+=z.sv||0;(gone(z)?A.brak:z.spr||z.s==='mniej'?A.spr:A.ok).push([x,z||{}])});
  var li=function(z,b){var x=z[0],y=z[1],i=L.i.indexOf(x);return '<li><div><b>'+esc(x.n)+'</b>'+(y.n?'<small>'+esc(y.n)+'<br>w koszyku: '+y.q+(y.pr?' · '+esc(y.pr)+' zł':'')+(y.pm?' · '+esc(y.pm):'')+(y.s==='mniej'?' · mniej niż na liście':'')+(y.spr?' · '+esc(y.spr):'')+'</small>':'<small>'+(y.s==='skip'?'pominięte':'nie mam pewnego trafienia')+(x.l?' · '+esc(x.l):'')+'</small>')+(y.al&&y.al.length&&b!=='ok'?'<small>Inne: '+y.al.map(function(q){return esc(q.n)+(q.pr?' ('+esc(q.pr)+' zł)':'')}).join('; ')+'</small>':'')+'</div><button class="l" data-a="swap" data-i="'+i+'">'+(y.n?'Zamień':'Wybierz')+'</button></li>'},
  sec=function(t,l,k){return l.length?'<h4>'+t+' ('+l.length+')</h4><ul>'+l.map(function(z){return li(z,k)}).join('')+'</ul>':''};
  return '<div class="n">Dodane: '+(A.spr.length+A.ok.length)+' z '+L.i.length+'</div><p class="m">'+(sv>=1?'Równorzędne tańsze produkty: ok. '+sv.toFixed(2).replace('.',',')+' zł mniej niż pierwsze trafienia. ':'')+'Sprawdź koszyk przed zamówieniem.</p>'+(V.note?'<div class="e">'+esc(V.note)+'</div>':'')+'<div class="a" style="margin:0 0 6px"><a class="g" href="/basket">Zobacz koszyk</a></div>'+sec('Zerknij',A.spr,'spr')+sec('Do wybrania',A.brak,'brak')+(A.ok.length?'<details><summary>Pewne trafienia ('+A.ok.length+')</summary><ul>'+A.ok.map(function(z){return li(z,'ok')}).join('')+'</ul></details>':'')}
R.addEventListener('submit',function(e){e.preventDefault();var v=e.target.querySelector('input').value.trim();if(v)show(v)});
R.addEventListener('click',function(e){var b=e.target.closest('[data-a]');if(!b)return;var a=b.dataset.a,i=b.dataset.i;
  if(a==='open'){V.open=true;draw()}
  else if(a==='min'){V.open=false;draw()}
  else if(a==='paste'){(navigator.clipboard&&navigator.clipboard.readText?navigator.clipboard.readText():Promise.reject()).then(function(t){if(!take(t))V.msg='W schowku nie ma listy z Planera.';draw()}).catch(function(){V.msg='Safari nie dało dostępu do schowka.';draw()})}
  else if(a==='auto'){V.started=true;V.note='';auto()}
  else if(a==='hand'){V.started=true;if(L.res[item()&&item().k])next();show()}
  else if(a==='peek'){V.peek=!V.peek;V.open=true;draw()}
  else if(a==='stop'){var sm=++run;delete L.go;save();V.mode='';V.msg='';V.busy=false;V.cards=null;V.started=true;draw();wait(1300).then(function(){if(sm===run)show()})}
  else if(a==='pick')pick(i)
  else if(a==='less'||a==='more'){var c=V.cards.filter(function(x){return x.id===i})[0],n=V.sel===i&&V.n?V.n:prop(item(),c);V.sel=i;V.n=Math.min(30,Math.max(1,n+(a==='more'?1:-1)));draw()}
  else if(a==='skip'){V.swap=null;L.res[item().k]={s:'skip'};if(next())show();else{V.cards=null;save();draw()}}
  else if(a==='swap'){var si=L.i[+i],sr=L.res[si.k]||{};V.swap={k:si.k,id:sr.id||'',g:sr.o!=null?sr.o:sr.g||0,n:sr.n||''};V.note='';L.at=+i;save();V.started=true;show()}
  else if(a==='back'){run++;V.swap=null;V.busy=false;V.cards=null;L.at=L.i.length;save();draw()}
});
host.addEventListener('planer-open',function(){take(location.hash);V.open=true;draw()});
window.addEventListener('hashchange',function(){if(take(location.hash)){V.started=false;V.cards=null;run++;V.busy=false;V.mode='';V.msg='';draw()}});
draw();
})();
