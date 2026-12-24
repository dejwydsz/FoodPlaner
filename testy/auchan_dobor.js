// Dobór produktów na prawdziwych wynikach Auchan (auchan_wyniki_*.json). node testy/auchan_dobor.js [-v]
const fs=require('fs'),path=require('path'),src=fs.readFileSync(path.join(__dirname,'../auchan/planer-auchan.user.js'),'utf8');
const cut=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b));
const api=new Function('var W={};'+src.match(/var KL=[^\n]*/)[0]+cut('function nrm(','function txt(')+cut('/* ---- dopasowanie','/* ---- przebieg')+cut('/* 2 = pewne','/* ---- wygl'.length?'function item(':'')+'return {rank,packs,sure,why,phrase,W}');
module.exports={load(){const o={};for(const f of fs.readdirSync(__dirname).filter(f=>/^auchan_wyniki_.*json$/.test(f)))Object.assign(o,JSON.parse(fs.readFileSync(path.join(__dirname,f))));return o},pick(it,rows){const a=api(),cs=a.rank(it,a.phrase(it),rows.map(r=>({id:r[0],n:r[1],pr:r[2],un:r[3],ok:!r[4],pm:r[5]||'',mr:!!r[6],q:0}))),c=cs[0];return {c,lv:a.sure(it,c),g:c?a.packs(it,c):0,cs}}};
