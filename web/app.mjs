import {$,el,select,link,stats,data,download,toCsv,number} from './ui.mjs?v=4';
import {labels,procedures,filter,totals,key,ties,groups,money,amount,fiscal,period,evidence} from './model.mjs?v=4';

const uniq=vals=>[...new Set(vals)].sort();
const controls=['scope','tag','vendor','period','quarter','dept','instrument','procedure','query','order','by','metric'];
let book,related,list=[],limit=25,pinned={},expanded=false;
function state(){
 return {...Object.fromEntries(controls.map(id=>[id,$(id).value])),...pinned};
}
function url(settings,anchor='compare'){
 const params=new URLSearchParams();
 for(const [k,v] of Object.entries(settings))if(v&&v!==({by:'vendor',metric:'rows',order:'new'})[k])params.set(k,v);
 return './'+(params.size?'?'+params:'')+'#'+anchor;
}
const selection=()=>Object.entries(state()).filter(([k,v])=>v&&!['by','metric','order'].includes(k)).map(([k,v])=>$(k)?.selectedOptions?.[0]?.textContent||v).join(' · ');
function record(r){
 const article=el('article',undefined,'record');
 const instrument=labels[r[3]]||r[3];
 article.append(el('span',period(r[0])+' · '+instrument,'pill'),el('h3',r[9]||r[1]),el('p',book.departments[r[2]]));
 const label=r[3]==='C'?'Original contract':r[3]==='A'?'Signed change':'Reported contract value';
 article.append(el('p',label+' · '+money(['C','A'].includes(r[3])?amount(r):r[6]),'money'));
 const excerpt=evidence(r,book.terms,$('tag').value);
 if(excerpt){
  const p=el('p',excerpt[0],'quote');p.append(el('mark',excerpt[1]),excerpt[2]);article.append(p);
 }else article.append(el('p',r[10]||r[15]||'No description supplied'));
 const matches=related.get(key(r))||[];
 if(matches.length>1)article.append(link('Follow all '+number(matches.length)+' saved filings with this department and ID →',url({dept:r[2],id:r[8].trim(),order:'old'},'records')));
 const info=el('details');info.append(el('summary','Read the filing and check the amounts'));
 info.append(el('p','Original value '+money(r[4])+' · Amendment '+money(r[5])+' · Contract value at disclosure '+money(r[6])),
   el('p','Procurement ID '+(r[8]||'unavailable')+' · Contract date '+(r[11]||'unavailable')),
   el('p',(r[18]?'Selected supplier family · '+r[1]:'Included by wording only')+' · '+(r[12].join(', ')||'No matching product or cloud wording')));
 for(const [k,title] of [[10,'Description'],[13,'Comments'],[14,'Additional comments'],[15,'Description en français'],[16,'Commentaires'],[17,'Commentaires supplémentaires']]){
  if(!r[k])continue;
  const p=el('p',r[k]);if(k>=15)p.lang='fr';info.append(el('strong',title),p);
 }
 info.append(el('p','Solicitation · '+(procedures[r[20]]||r[20]||'Unreported')+' · Bid entry '+(r[19]||'unreported')),
  el('p','A zero can mean the bid count did not apply. A one can also appear on a non-competitive purchase. Check the procedure before interpreting the count.','small'));
 if(r[7])info.append(link('Open federal reference '+r[7]+' ↗','https://search.open.canada.ca/contracts/record/'+encodeURIComponent(r[2]+','+r[7])),
  ' · ',link('French filing ↗','https://rechercher.ouvert.canada.ca/contrats/record/'+encodeURIComponent(r[2]+','+r[7])),el('p',''),link('Link to this reference',url({dept:r[2],ref:r[7]},'records')));
 article.append(info);
 return article;
}
function showRows(){
 $('rows').replaceChildren(...list.slice(0,limit).map(record));
 $('more').hidden=limit>=list.length;
}
function chart(){
 const options=state(),{by,metric}=options;
 const time=['year','quarter'].includes(by);
 const values=groups(list,by,metric);
 const max=Math.max(0,...values.map(r=>Math.abs(r.value??0)));
 $('heading').textContent=options.tag?'Filings mentioning '+options.tag:options.vendor||book.departments[options.dept]||'Federal disclosures';
 const caption=$('selection');
 caption.textContent=selection()||'All included filings · '+period(book.firstPeriod)+' through '+period(book.latestPeriod);
 if(options.tag){
   if(caption.textContent===options.tag)caption.textContent='';
   caption.append(' A wording match can include training, consulting or unrelated text. ');
   if(options.tag==='Copilot')caption.append(link('Why is a music delegation here?','./stories/copilot-music/'));
 }
 $('legend').textContent=(time?'Only periods with matching filings appear. ':'Ranked by size, including the magnitude of cuts. ')+
  (metric==='change'?'Striped bars with a minus sign show net reductions. ':'')+
  (metric==='rows'?'':'A dash means no applicable amount. ')+'Select a bar to see the records.';
 const visible=time||expanded?values:values.slice(0,10);
 $('bars').replaceChildren(...visible.map(({key:k,value,n})=>{
  const label=by==='dept'?book.departments[k]:by==='year'?fiscal(k):by==='quarter'?period(k):k;
  const next={...options,...(by==='quarter'?{period:k.slice(0,9),quarter:k.slice(-2)}:{[by==='year'?'period':by]:k})};
  if(metric==='original'){next.instrument='C';next.order='high';}
  if(metric==='change'){next.instrument='A';next.order=value<0?'low':'high';}
  const row=link('',url(next,'records'));row.className='bar';
  const track=el('span','','track'),fill=el('i','',value<0?'fill negative':'fill');
  fill.style.width=(max?100*Math.abs(value??0)/max:0)+'%';track.append(fill);
  const val=value===null?'—':metric==='rows'?number(value):money(value);
  row.append(el('span',label),track,el('span',val,'number'));row.title=number(n)+' matching filings · Open underlying records';
  return row;
 }));
 $('longer').hidden=time||values.length<=10;
 $('longer').textContent=expanded?'Show the first ten':'Show all '+number(values.length);
 const years=uniq(list.map(r=>r[0].slice(0,9)));
 const incomplete=years.filter(y=>book.periods.filter(p=>p.startsWith(y)).length<4);
 $('coverage').textContent=(incomplete.length?incomplete.map(y=>fiscal(y)+' includes '+book.periods.filter(p=>p.startsWith(y)).map(p=>p.slice(-2)).join(' and ')).join('. ')+'. Compare the same quarters across years. ':'')+
   (list.length?'Some suppliers appear only when the filing mentions a tracked term. See how the selection works below.':'No matches. Remove a filter or try a broader search.');
}
function render(){
 const options=state();
 list=filter(book.rows,{...options,year:options.period});limit=25;
 const t=totals(list);
 const has=k=>list.some(r=>r[3]===k&&amount(r)!==null);
 stats([['Matching filings',number(list.length)],['Originals · '+number(t.awards)+' contract rows',money(has('C')?t.original:null)],['Net change · '+number(t.amendments)+' amendments',money(has('A')?t.change:null)]]);
 $('count').textContent=number(list.length)+' matching filings. '+(t.missing?number(t.missing)+' missing amounts are excluded. ':'')+
  (options.id?'These rows share a procurement ID. Check dates and suppliers before treating them as one contract.':'Open a filing to see the source wording and federal reference.');
 $('share').href=url(options);
 $('jump').textContent='See '+number(list.length)+' matching filings ↓';
 $('pin').replaceChildren();
 if(options.id||options.ref)$('pin').append('Limited to '+(options.id?'procurement ID '+options.id:'reference '+options.ref)+' · ',link('Remove this limit',url({...options,id:'',ref:''},'search')));
 $('export').disabled=!list.length;
 chart();showRows();
}
async function loadBook(){
 if(typeof DecompressionStream!=='undefined'){
  try{
   const r=await fetch('./data/edition.gz');
   if(r.ok)return await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).json();
  }catch{/* Older browsers and hosts may decode the gzip automatically. */}
 }
 return data('./data/contracts.json');
}
async function start(){
 book=await loadBook();related=ties(book.rows);
 const options=(items,label)=>[['',label],...items.map(x=>[x,x])];
 select('vendor',options(uniq(book.rows.map(r=>r[1])),'All included suppliers'));
 select('tag',options(uniq(book.rows.flatMap(r=>r[12])),'Any wording'));
 select('period',[['','All fiscal years'],...uniq(book.rows.map(r=>r[0].slice(0,9))).reverse().map(v=>[v,fiscal(v)])]);
 select('dept',[['','All departments'],...Object.entries(book.departments).sort((a,b)=>a[1].localeCompare(b[1]))]);
 select('instrument',[['','All types'],...Object.entries(labels)]);
 select('procedure',[['','All procedures'],...Object.entries(procedures)]);
 const params=new URLSearchParams(location.search);
 for(const name of ['id','ref'])if(params.get(name))pinned[name]=params.get(name);
 for(const id of controls){
  const input=$(id),value=params.get(id);
  if(value!==null&&(id==='query'||[...input.options].some(o=>o.value===value)))input.value=value;
  input.addEventListener('input',()=>{expanded=false;render();});
 }
 if(pinned.id||pinned.ref)$('dept').disabled=true;
 $('longer').onclick=()=>{expanded=!expanded;chart();};
 $('more').onclick=()=>{limit+=50;showRows();};
 $('export').onclick=()=>download('federal-contract-disclosures.csv',toCsv([book.fields,...list]));
 for(const [title,values] of [['Words in descriptions or comments',book.terms],['Supplier spellings checked, including names with no current matches',book.aliases]]){
  $('rules').append(el('h3',title));
  for(const [k,v] of Object.entries(values))$('rules').append(el('p',k+' · '+v.join(', ')));
 }
 $('controls').disabled=false;render();
 if(['#records','#compare','#search','#method'].includes(location.hash))$(location.hash.slice(1)).scrollIntoView();
}
start().catch(()=>{$('edition').textContent='The interactive directory could not load. Open one of the four contract histories below or try the federal source.';});
