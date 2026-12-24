// ==UserScript==
// @name         Planer → koszyk Auchan
// @description  Przenosi listę zakupów z Planera do koszyka na zakupy.auchan.pl. Nie zamawia, nie płaci, nie omija zabezpieczeń.
// @version      0.1.0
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
var KL='planer.lista',KW='planer.wybory',D={jajka:'jaja z wolnego wybiegu',filet:'filet z piersi kurczaka'};
var ls={get:function(k){try{return JSON.parse(localStorage.getItem(k))}catch(e){return null}},set:function(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(e){}}};
function nrm(s){return String(s||'').toLowerCase().replace(/ł/g,'l').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/\s+/g,' ').trim()}
function txt(e){return e?(e.textContent||'').replace(/\s+/g,' ').trim():''}
function lab(b){return (b.getAttribute('aria-label')||txt(b)).replace(/\s+/g,' ').trim()}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function wait(ms){return new Promise(function(r){setTimeout(r,ms)})}
function until(f,ms){var t=Date.now();return new Promise(function(res){(function go(){var v=null;try{v=f()}catch(e){}if(v)return res(v);if(Date.now()-t>ms)return res(null);setTimeout(go,120)})()})}
/* lista z Planera: #planer=<base64url JSON>; [[klucz,nazwa,potrzeba,jednostka,opakowań,opis,wielkość opakowania]] */
function decode(s){var m=/planer=([\w-]+)/.exec(s||'');if(!m)return null;try{var b=atob(m[1].replace(/-/g,'+').replace(/_/g,'/')),a=new Uint8Array(b.length);for(var i=0;i<b.length;i++)a[i]=b.charCodeAt(i);var j=JSON.parse(new TextDecoder().decode(a));if(!j||!Array.isArray(j.i))return null;
  return {id:String(j.t||''),i:j.i.filter(function(x){return Array.isArray(x)&&x[0]&&x[1]}).slice(0,200).map(function(x){return {k:String(x[0]),n:String(x[1]),need:+x[2]||0,u:String(x[3]||''),p:Math.min(30,Math.max(1,+x[4]||1)),l:String(x[5]||''),pk:+x[6]||0}}),at:0,res:{}}}catch(e){return null}}
var L=ls.get(KL),W=ls.get(KW)||{},V={open:false,mode:'',msg:'',cards:null,q:'',busy:false,n:0},run=0;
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
  var pr=/Cena\s*(\d[\d\s]*,\d\d)\s*zł/.exec(t),un=/\((\d[^()]*zł\/[^()]+)\)/.exec(t);out.push({id:id,n:txt(h),pr:pr?pr[1]:'',un:un?un[1]:'',q:qty(c),ok:!!addB(c)||qty(c)>0})});return out}
function find(id){var r=null;[].some.call((document.querySelector('main')||document.body).querySelectorAll('h3'),function(h){var a=h.closest('a[href*="/products/"]');if(a&&pid(a)===id){r=cardOf(a,id);return !!r}});return r}
function btns(c){return [].filter.call(c.querySelectorAll('button'),function(b){return !b.disabled})}
function addB(c){return btns(c).filter(function(b){return /^Dodaj( produkt .* do koszyka)?$/i.test(lab(b))})[0]}
function spin(c){return c.querySelector('[role=spinbutton],input[type=number]')}
function qty(c){var s=spin(c);if(s){var v=parseFloat(String(s.value||s.getAttribute('aria-valuenow')||txt(s)).replace(',','.'));if(v>0)return v}var m=/ilość tej pozycji:\s*(\d+)/i.exec(txt(c));return m?+m[1]:0}
function incB(c){var b=btns(c).filter(function(x){return /^Zwiększ/i.test(lab(x))})[0];return b||null}
function login(){return [].some.call(document.querySelectorAll('[role=dialog] h1,[role=dialog] h2'),function(h){return /Twój adres|Zaloguj/i.test(txt(h))})}
async function search(q){
  var nq=nrm(q),prev=cards().map(function(c){return c.id}).join();if(curQ()===nq&&prev)return cards();
  var inp=await until(sinput,9000);if(!inp)throw 'blok';
  var set=Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set;inp.focus({preventScroll:true});set.call(inp,q);inp.dispatchEvent(new Event('input',{bubbles:true}));await wait(250);
  var b=[].filter.call(sbox().querySelectorAll('button'),function(x){return /^Wyszukaj/i.test(lab(x))})[0]||sbox().querySelector('button[type=submit]');if(b)b.click();
  if(!await until(function(){return curQ()===nq},6000)){if(!sinput())throw 'blok';save();location.assign('/search?q='+encodeURIComponent(q));await wait(20000);throw 'blok'}
  var t0=Date.now(),last='',since=0;
  var r=await until(function(){var c=cards(),k=c.map(function(x){return x.id}).join();if(k!==last){last=k;since=Date.now();return null}if(!k)return Date.now()-t0>5000?[]:null;if(k===prev&&Date.now()-t0<2500)return null;return Date.now()-since>450?c:null},12000);
  if(!r&&!sinput())throw 'blok';try{inp.blur()}catch(e){}return r||[]}
/* dokłada do docelowej ilości i sprawdza stan koszyka na karcie po każdym kliknięciu */
async function put(id,goal){var my=run,c=find(id);if(!c)return 0;var q=qty(c),guard=0;while(my===run&&q<goal&&guard++<40){c=find(id);if(!c)break;var b=q>0?incB(c):addB(c);if(!b)break;b.click();var was=q,nq=await until(function(){var x=find(id),v=x?qty(x):0;return v>was?v:null},8000);if(!nq)break;q=nq;await wait(350)}return q}
/* ---- dopasowanie ---- */
function size(n){var s=nrm(n).replace(/,/g,'.'),m=/(\d+)\s*x\s*(\d+(?:\.\d+)?)\s*(kg|g|ml|l)\b/.exec(s),f=1,a;if(m){f=+m[1];a=[0,m[2],m[3]]}else{var re=/(\d+(?:\.\d+)?)\s*(kg|g|ml|l|sztuk\w*|szt)\b/g,x;while((x=re.exec(s)))a=x;if(!a)return null}
  var v=f*parseFloat(a[1]);return a[2]==='kg'?{v:v*1000,u:'g'}:a[2]==='l'?{v:v*1000,u:'ml'}:/^szt/.test(a[2])?{v:v,u:'szt.'}:{v:v,u:a[2]}}
/* towar luzem, a potrzeba w sztukach: kiść ma liczbę sztuk w nazwie; w innym razie liczy się przelicznik z ostatniego wyboru */
function loose(it,c){return it.u==='szt.'&&/na wag|kisc|\bluz|ok\.? ?\d/.test(nrm(c.n))}
function known(it,c){var m=/(\d+) ?- ?(\d+) ?szt/.exec(nrm(c.n)),w=W[it.k];return m?1/+m[2]:w&&w.id===c.id&&w.r?w.r:0}
function packs(it,c){if(loose(it,c)){var k=known(it,c);return k&&it.need>0?Math.min(30,Math.max(1,Math.ceil(it.need*k-0.1))):1}var s=size(c.n);if(s&&it.need>0&&s.u===it.u&&s.v>0)return Math.min(30,Math.max(1,Math.ceil(it.need/s.v-0.1)));return it.p}
function words(s){return nrm(s).split(/[^a-z0-9]+/).filter(function(w){return w.length>2&&!/^(dla|typu|oraz|bez|lub)$/.test(w)})}
/* „Czosnek” to nie „Czosnek granulowany”: takie trafienia nigdy nie idą automatem */
var PRZ=/^(prazon|granul|susz|marynow|mroz|chips|sos$|przypraw|smak|napoj|prosz|krem|zup|baton|ciast|herbat|sok$|konserw|kiszon|pasteryz|wedzon|sterylizow|karm|szampon|plyn|przecier|konfitur|dzem|deser|danie|salatk)/;
function score(q,it,c,ix){var a=words(q),b=words(c.n),hit=a.filter(function(w){var k=w.slice(0,Math.max(4,w.length-2));return b.some(function(x){return x.indexOf(k)===0})}).length/(a.length||1),s=hit*3-ix*.06;
  if(a[0]&&b[0]&&b[0].indexOf(a[0].slice(0,4))===0)s+=.5;var z=size(c.n);if(z&&it.pk&&z.u===it.u)s+=.6*Math.min(z.v,it.pk)/Math.max(z.v,it.pk);if(/^bio\b| bio /.test(nrm(c.n)))s-=.3;var ps=b.some(function(x){return PRZ.test(x)&&!a.some(function(w){return w.slice(0,4)===x.slice(0,4)})});if(ps)s-=1;return {s:s,hit:hit,ps:ps}}
function rank(it,q,cs){var w=W[it.k];return cs.map(function(c,i){var r=score(q,it,c,i);c.s=r.s;c.hit=r.hit;c.ps=r.ps;c.mine=!!(w&&w.id===c.id);if(c.mine)c.s+=10;return c}).filter(function(c){return c.ok}).sort(function(a,b){return b.s-a.s})}
function phrase(it){return (W[it.k]&&W[it.k].q)||D[it.k.replace(/^p_/,'')]||it.n.replace(/\(.*?\)/g,' ').split('/')[0].replace(/\s+/g,' ').trim()}
/* ---- przebieg ---- */
function item(){return L&&L.i[L.at]}
function left(){return L?L.i.filter(function(x){return !L.res[x.k]}).length:0}
function next(){var i=L.at;for(var n=1;n<=L.i.length;n++){var j=(i+n)%L.i.length;if(!L.res[L.i[j].k]){L.at=j;save();return true}}L.at=L.i.length;save();return false}
function fail(e){V.busy=false;V.mode='';V.msg=e==='blok'?'Nie widzę wyszukiwarki Auchan. Jeśli sklep prosi o potwierdzenie albo logowanie, zrób to i dotknij „Szukaj”.':'Coś poszło nie tak. Dotknij „Szukaj”, żeby spróbować ponownie.';draw()}
async function show(q){var it=item();if(!it){draw();return}var my=++run;V.q=q||phrase(it);V.cards=null;V.busy=true;V.msg='';V.n=0;V.sel='';draw();
  try{var c=await search(V.q);if(my!==run)return;V.cards=rank(it,V.q,c);V.busy=false;draw()}catch(e){if(my===run)fail(e)}}
function done(it,c,q,goal,g){L.res[it.k]={g:g,s:q>=goal?'ok':'mniej',id:c.id,n:c.n,q:q,pr:c.pr};save()}
async function pick(id){var it=item(),c=(V.cards||[]).filter(function(x){return x.id===id})[0];if(!it||!c||V.busy)return;var n=V.sel===id&&V.n?V.n:packs(it,c),my=++run;V.busy=true;V.msg='';draw();
  var q=await put(id,c.q+n);if(my!==run)return;V.busy=false;if(q<=c.q){V.msg=login()?'Auchan pyta o adres lub logowanie. Zaloguj się, potem dotknij „Szukaj”.':'Auchan nie potwierdził dodania. Sprawdź koszyk i spróbuj jeszcze raz.';draw();return}
  W[it.k]={id:c.id,n:c.n};if(loose(it,c)&&it.need>0)W[it.k].r=n/it.need;if(nrm(V.q)!==nrm(it.n))W[it.k].q=V.q;ls.set(KW,W);done(it,c,q,c.q+n,n);if(next())show();else{V.cards=null;draw()}}
async function auto(){if(V.busy)return;var my=++run,odd={};V.mode='auto';V.busy=true;V.msg='';if(!item()||L.res[item().k])next();
  try{for(;;){var it=item();if(!it||my!==run)break;if(odd[it.k])break;V.q=phrase(it);V.cards=null;draw();var cs=rank(it,V.q,await search(V.q));if(my!==run)return;var c=cs[0],sure=c&&(c.mine||(!W[it.k]&&c.hit>=.99&&!c.ps))&&(!loose(it,c)||known(it,c));
    if(sure){var g=packs(it,c),w0=0;L.i.forEach(function(x){var z=L.res[x.k];if(x!==it&&z&&z.id===c.id)w0+=z.g||0});var q=await put(c.id,w0+g);if(my!==run)return;if(q<1){V.mode='';V.busy=false;V.cards=cs;V.msg=login()?'Auchan pyta o adres lub logowanie. Zaloguj się i uruchom automat ponownie.':'Auchan nie potwierdził dodania. Zatrzymałem automat.';draw();return}done(it,c,q,w0+g,g)}else odd[it.k]=1;
    var i=L.at,ok=false;for(var n=1;n<=L.i.length;n++){var j=(i+n)%L.i.length,k=L.i[j].k;if(!L.res[k]&&!odd[k]){L.at=j;ok=true;break}}save();if(!ok)break;await wait(900+Math.random()*700)}}
  catch(e){if(my===run)fail(e);return}
  if(my!==run)return;V.mode='';V.busy=false;var u=L.i.findIndex(function(x){return !L.res[x.k]});if(u<0){L.at=L.i.length;V.cards=null;save();draw()}else{L.at=u;save();V.note='Te produkty wybierz sam, bo nie mam pewnego dopasowania.';await show()}}
/* ---- wygląd ---- */
var host=document.createElement('div');host.id='planer-auchan';host.style.cssText='position:fixed;left:0;right:0;bottom:0;z-index:2147483647;pointer-events:none';document.documentElement.appendChild(host);var R=host.attachShadow({mode:'open'});
var CSS=':host{all:initial}*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}.w{font:16px/1.4 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;color:#14211b;pointer-events:none;display:flex;justify-content:center;padding:0 8px calc(env(safe-area-inset-bottom,0px) + 8px)}.p,.f{pointer-events:auto}.f{border:0;border-radius:999px;background:#17734f;color:#fff;font:600 15px/1 inherit;font-family:inherit;padding:14px 18px;box-shadow:0 6px 20px rgba(0,0,0,.3)}.p{width:min(460px,100%);max-height:62vh;display:flex;flex-direction:column;background:#f6f8f5;border-radius:24px;box-shadow:0 10px 40px rgba(0,0,0,.35);overflow:hidden}.h{display:flex;align-items:center;gap:8px;padding:12px 14px 6px}.h b{flex:1;font-size:15px}.b{overflow:auto;-webkit-overflow-scrolling:touch;padding:0 14px 12px}button{font:inherit;color:inherit;cursor:pointer}.x{width:44px;height:44px;border:0;border-radius:50%;background:rgba(20,33,27,.08);font-size:18px;flex:none}.n{font-size:20px;font-weight:700;letter-spacing:-.01em;margin:2px 0 0}.m{color:#55655c;font-size:14px;margin:2px 0 8px}.s{display:flex;gap:8px;margin:0 0 8px}.s input{flex:1;min-width:0;font:inherit;padding:10px 12px;border-radius:12px;border:1px solid #d3dbd4;background:#fff;color:inherit}.g{border:0;border-radius:12px;background:#17734f;color:#fff;font-weight:600;padding:10px 14px;min-height:44px}.l{border:0;border-radius:12px;background:rgba(20,33,27,.08);font-weight:600;padding:10px 14px;min-height:44px}.c{background:#fff;border:1px solid #dfe5df;border-radius:16px;padding:10px 12px;margin:0 0 8px}.c.t{border:2px solid #17734f}.c u{text-decoration:none;font-size:12px;font-weight:700;color:#17734f;display:block}.c span{display:block;font-weight:600;line-height:1.3}.r{display:flex;align-items:center;gap:6px;margin-top:6px}.r small{flex:1;color:#55655c;font-size:13.5px;line-height:1.3}.r .q{width:44px;padding:0}.r i{font-style:normal;min-width:24px;text-align:center;font-weight:600}.e{background:#fdecd8;color:#7a3e06;border-radius:12px;padding:10px 12px;margin:0 0 8px;font-size:14.5px}.a{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 0}.a button,.a a{flex:1 1 40%;text-align:center;text-decoration:none}.bar{height:4px;border-radius:2px;background:rgba(20,33,27,.1);margin:0 14px 8px;overflow:hidden}.bar i{display:block;height:100%;background:#17734f}ul{margin:0;padding:0;list-style:none}li{padding:8px 0;border-top:1px solid #dfe5df;font-size:14.5px}li small{display:block;color:#55655c}button:disabled{opacity:.45}@media(prefers-color-scheme:dark){.w{color:#e9efea}.p{background:#161d19}.c,.s input{background:#202924;border-color:#33403a}.c.t{border-color:#4cc38a}.c u{color:#6fd6a4}.m,.r small,li small{color:#a3b1a8}.x,.l{background:rgba(255,255,255,.12)}li{border-color:#33403a}.e{background:#4a2d10;color:#ffd9ad}}';
function draw(){var h,it=item(),tot=L?L.i.length:0,dn=L?Object.keys(L.res).length:0,y=(R.querySelector('.b')||{}).scrollTop||0,sm=draw.k===(it&&it.k)+V.busy;draw.k=(it&&it.k)+V.busy;
  if(!V.open){h='<button class="f" data-a="open">Planer'+(L?' '+dn+'/'+tot:'')+'</button>'}
  else{h='<div class="p" role="region" aria-label="Planer"><div class="h"><b>'+(L?'Z Planera: '+dn+' z '+tot:'Planer')+'</b><button class="x" data-a="min" aria-label="Zwiń">⌄</button></div>'+(L?'<div class="bar"><i style="width:'+(tot?dn/tot*100:0)+'%"></i></div>':'')+'<div class="b">'+(V.msg?'<div class="e" role="status">'+esc(V.msg)+'</div>':'');
    if(!L)h+='<p class="m">Nie mam jeszcze listy. Otwórz Auchan przyciskiem w Planerze albo wklej listę, którą Planer skopiował.</p><button class="g" data-a="paste">Wklej listę</button>';
    else if(V.mode==='auto')h+='<div class="n">'+esc(it?it.n:'')+'</div><p class="m">Szukam i dodaję… Zostań na tej stronie.</p><button class="l" data-a="stop">Zatrzymaj</button>';
    else if(!V.cards&&!V.busy&&!V.msg&&left()&&!V.started)h+='<p class="m">Zaloguj się w Auchan, zanim zaczniesz. Automat dodaje tylko pewne trafienia, resztę wybierzesz sam. Zamówienie i płatność robisz Ty.</p><div class="a"><button class="g" data-a="auto">Dodaj automatycznie</button><button class="l" data-a="hand">Wybieram sam</button></div>';
    else if(it){h+='<div class="n">'+esc(it.n)+'</div><p class="m">'+esc(it.l)+'</p>'+(V.note?'<p class="m">'+esc(V.note)+'</p>':'')+'<form class="s"><input type="search" enterkeyhint="search" aria-label="Fraza wyszukiwania" value="'+esc(V.q)+'"><button class="g" type="submit"'+(V.busy?' disabled':'')+'>Szukaj</button></form>';
      if(V.busy)h+='<p class="m">Chwila…</p>';else if(V.cards){if(!V.cards.length)h+='<p class="m">Brak dostępnych wyników. Zmień frazę albo pomiń.</p>';
        h+=V.cards.slice(0,6).map(function(c,i){var n=V.sel===c.id&&V.n?V.n:packs(it,c),top=c.mine||(i===0&&c.hit>=.5&&!c.ps);return '<div class="c'+(top?' t':'')+'">'+(c.mine?'<u>Twój ostatni wybór</u>':top?'<u>Najlepsze trafienie</u>':'')+'<span>'+esc(c.n)+'</span><div class="r"><small>'+esc(c.pr?c.pr+' zł':'')+(c.un?'<br>'+esc(c.un):'')+(c.q?'<br>w koszyku: '+c.q:'')+'</small><button class="l q" data-a="less" data-i="'+c.id+'" aria-label="Mniej">−</button><i>'+n+'</i><button class="l q" data-a="more" data-i="'+c.id+'" aria-label="Więcej">+</button><button class="g" data-a="pick" data-i="'+c.id+'">Dodaj</button></div></div>'}).join('')}
      h+='<div class="a"><button class="l" data-a="skip"'+(V.busy?' disabled':'')+'>Pomiń</button><button class="l" data-a="auto"'+(V.busy?' disabled':'')+'>Dalej automatem</button></div>'}
    else h+=summary();
    h+='</div></div>'}
  R.innerHTML='<style>'+CSS+'</style><div class="w">'+h+'</div>';if(sm){var b=R.querySelector('.b');if(b)b.scrollTop=y}}
function summary(){var ok=[],no=[];L.i.forEach(function(x){var r=L.res[x.k];(r&&r.s!=='skip'?ok:no).push([x,r])});
  return '<div class="n">Gotowe</div><p class="m">Sprawdź koszyk przed zamówieniem.</p>'+(no.length?'<ul>'+no.map(function(z){return '<li><b>'+esc(z[0].n)+'</b><small>pominięte · '+esc(z[0].l)+'</small></li>'}).join('')+'</ul>':'')+'<ul>'+ok.map(function(z){return '<li>'+esc(z[0].n)+' → <b>'+esc(z[1].n)+'</b><small>w koszyku: '+z[1].q+(z[1].pr?' · '+esc(z[1].pr)+' zł':'')+(z[1].s==='mniej'?' · mniej niż na liście':'')+'</small></li>'}).join('')+'</ul><div class="a">'+(no.length?'<button class="l" data-a="again">Wróć do pominiętych</button>':'')+'<a class="g" href="/basket">Zobacz koszyk</a></div>'}
R.addEventListener('submit',function(e){e.preventDefault();var v=e.target.querySelector('input').value.trim();if(v)show(v)});
R.addEventListener('click',function(e){var b=e.target.closest('[data-a]');if(!b)return;var a=b.dataset.a,i=b.dataset.i;
  if(a==='open'){V.open=true;draw()}
  else if(a==='min'){V.open=false;draw()}
  else if(a==='paste'){(navigator.clipboard&&navigator.clipboard.readText?navigator.clipboard.readText():Promise.reject()).then(function(t){if(!take(t))V.msg='W schowku nie ma listy z Planera.';draw()}).catch(function(){V.msg='Safari nie dało dostępu do schowka.';draw()})}
  else if(a==='auto'){V.started=true;V.note='';auto()}
  else if(a==='hand'){V.started=true;if(L.res[item()&&item().k])next();show()}
  else if(a==='stop'){var sm=++run;V.mode='';V.cards=null;V.started=true;draw();wait(1300).then(function(){if(sm===run)show()})}
  else if(a==='pick')pick(i)
  else if(a==='less'||a==='more'){var c=V.cards.filter(function(x){return x.id===i})[0],n=V.sel===i&&V.n?V.n:packs(item(),c);V.sel=i;V.n=Math.min(30,Math.max(1,n+(a==='more'?1:-1)));draw()}
  else if(a==='skip'){L.res[item().k]={s:'skip'};if(next())show();else{V.cards=null;save();draw()}}
  else if(a==='again'){L.i.forEach(function(x){if((L.res[x.k]||{}).s==='skip')delete L.res[x.k]});L.at=L.i.findIndex(function(x){return !L.res[x.k]});save();V.started=true;show()}
});
host.addEventListener('planer-open',function(){take(location.hash);V.open=true;draw()});
window.addEventListener('hashchange',function(){if(take(location.hash)){V.started=false;V.cards=null;run++;V.busy=false;V.mode='';draw()}});
draw();
})();
