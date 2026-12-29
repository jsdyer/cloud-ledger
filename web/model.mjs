export const labels={A:'Amendment',C:'Contract',SOSA:'Standing offer or supply arrangement',unknown:'Instrument missing'};
export const procedures={AC:'Advance contract award notice',OB:'Open bidding',TC:'Traditional competitive',ST:'Selective tendering',TN:'Non-competitive'};
export const normalize=s=>String(s??'').normalize('NFD').replace(/\p{M}/gu,'').toLowerCase();
export const fiscal=p=>p.slice(0,4)+'–'+p.slice(7,9);
export const period=p=>fiscal(p)+' '+p.slice(-2);
export const money=n=>n===null?'Unavailable':format.format(n/100);
const format=new Intl.NumberFormat('en-CA',{style:'currency',currency:'CAD'});
export const amount=r=>r[3]==='C'?r[4]:r[3]==='A'?r[5]:null;
const fields=[10,13,14,15,16,17];
// The same bilingual descriptions repeat across thousands of filings.
// Fold each distinct string once per edition. A query word cannot cross
// the spaces between fields, so matching can stop on the first hit.
const searchFields=[7,8,1,9,...fields];
const indexes=new WeakMap();
function matcher(rows,words){
 if(!words.length)return ()=>true;
 let index=indexes.get(rows);
 if(!index){index=new Map();indexes.set(rows,index);}
 function contains(r,word){
  for(const k of searchFields){
   const value=r[k];
   if(value==null||value==='')continue;
   let key=index.get(value);
   if(key===undefined){
    key=typeof value==='string'&&!/[^\x00-\x7f]/.test(value)?value.toLowerCase():normalize(value);
    index.set(value,key);
   }
   if(key.includes(word))return true;
  }
  return false;
 }
 return r=>words.every(w=>contains(r,w));
}
export function valueLabel(row){
 if(row[3]==='C')return 'Original contract';
 if(row[3]!=='A')return 'Reported contract value';
 if(row[5]==null)return 'Change';
 return row[5]>0?'Increase':row[5]<0?'Reduction':'No change';
}
export function key(r){
 const id=r[8]?.trim();
 return r[2]&&id&&!/^(?:0+|n[\s./-]*a|none|null|unknown|not applicable|s[\s./-]*o|[-.]+)$/i.test(id)?r[2]+'|'+id:'';
}
export function ties(rows){
 const m=new Map();
 for(const r of rows){const k=key(r);if(!k)continue;if(!m.has(k))m.set(k,[]);m.get(k).push(r);}
 return m;
}
export function filter(rows,{scope='',tag='',vendor='',year='',quarter='',dept='',instrument='',procedure='',query='',id='',ref='',order='new'}={}) {
 const words=normalize(query).trim().split(/\s+/).filter(Boolean);
 const matches=matcher(rows,words);
 const result=rows.filter(r=>(scope!=='text'||r[12]?.length)&&(scope!=='named'||r[18])&&
  (!tag||r[12]?.includes(tag))&&(!vendor||r[1]===vendor)&&(!year||r[0].startsWith(year))&&
  (!quarter||r[0].endsWith(quarter))&&(!dept||r[2]===dept)&&(!instrument||r[3]===instrument)&&
  (!procedure||r[20]===procedure)&&(!id||r[8].trim()===id)&&(!ref||r[7]===ref)&&matches(r));
 if(order==='old')result.sort((a,b)=>a[0].localeCompare(b[0]));
 if(order==='high'||order==='low')result.sort((a,b)=>{
  const x=amount(a),y=amount(b);
  return x===null?Number(y!==null):y===null?-1:(order==='low'?x-y:y-x);
 });
 return result;
}
export function totals(rows){
 let original=0,change=0,awards=0,amendments=0,missing=0;
 for(const r of rows){
   if(r[3]==='C'){awards++;if(r[4]===null)missing++;else original+=r[4];}
   if(r[3]==='A'){amendments++;if(r[5]===null)missing++;else change+=r[5];}
 }
 return {original,change,awards,amendments,missing};
}
export function groups(rows,by,metric){
 const out=new Map();
 for(const r of rows){
  const k=by==='dept'?r[2]:by==='vendor'?r[1]:by==='quarter'?r[0]:r[0].slice(0,9);
  if(!out.has(k))out.set(k,{key:k,n:0,value:null});
  const entry=out.get(k);entry.n++;
  const value=metric==='rows'?1:metric==='original'&&r[3]==='C'?r[4]:metric==='change'&&r[3]==='A'?r[5]:null;
  if(value!==null)entry.value=(entry.value??0)+value;
 }
 const result=[...out.values()];
 return by==='year'||by==='quarter'?result.sort((a,b)=>a.key.localeCompare(b.key)):
  result.sort((a,b)=>Math.abs(b.value??-0)-Math.abs(a.value??-0)||Number(a.value===null)-Number(b.value===null)||a.key.localeCompare(b.key));
}
export function evidence(row,terms,tag){
 const chosen=tag?[tag]:row[12];
 for(const name of chosen)for(const k of fields){
  const s=row[k]||'';
  for(const phrase of terms[name]||[]){
   const pattern=new RegExp('\\b'+phrase.split(/[^\p{L}\d]+/u).join('[\\W_]+')+'\\b','iu');
   const m=pattern.exec(s);if(!m)continue;
   const a=Math.max(0,m.index-64),b=Math.min(s.length,m.index+m[0].length+105);
   return [(a?'…':'')+s.slice(a,m.index),m[0],s.slice(m.index+m[0].length,b)+(b<s.length?'…':'')];
  }
 }
 return null;
}
