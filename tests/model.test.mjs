import test from 'node:test';
import assert from 'node:assert/strict';
import {filter,totals} from '../web/model.mjs';
test('base values and signed amendments stay separate',()=>{
 const rows=[['2025-2026-Q3','Oracle','abc','C',30000,null,30000,'ref','po','Oracle','Support',''],['2026-2027-Q1','Oracle','abc','A',30000,-10000,20000,'amend','po','Oracle','Support','']];
 assert.deepEqual(totals(rows),{original:30000,change:-10000,awards:1,amendments:1,missing:0});
 assert.equal(filter(rows,{query:'AMEND',dept:'abc',year:'2026'}).length,1);
});

import {groups,ties,evidence} from '../web/model.mjs';
import {toCsv} from '../web/ui.mjs';
const example=['2023-2024-Q1','Reseller','org','C',100,null,100,'A','123','Reseller Inc','Services','2023-03-31',['Azure'],'','','','Formation Azure en français','',false,'','TC'];
const changes=[example,example.map((x,i)=>({0:'2024-2025-Q2',3:'A',5:-40,6:60,12:[],16:'',18:true})[i]??x)];
test('English and French evidence and named families remain independent',()=>{
 assert.deepEqual(filter(changes,{scope:'text',query:'FRANCAIS reseller',tag:'Azure'}),[example]);
 assert.deepEqual(filter(changes,{scope:'named',quarter:'Q2',procedure:'TC'}),[changes[1]]);
 assert.deepEqual(evidence(example,{Azure:['Azure']}),['Formation ','Azure',' en français']);
 assert.equal(filter(changes,{ref:'absent'}).length,0);
});
test('chart preserves unavailable amounts, actual zeros and signed cuts',()=>{
 assert.deepEqual(groups(changes,'year','change').map(g=>g.value),[null,-40]);
 assert.deepEqual(groups(changes,'vendor','original').map(g=>g.value),[100]);
 assert.deepEqual(groups(changes,'dept','rows').map(g=>g.value),[2]);
 assert.equal(groups([[...example.slice(0,3),'A',null,0]],'quarter','change')[0].value,0);
});
test('shared IDs can cross word filters but never cross departments or placeholders',()=>{
 const more=['other',''].map((org,i)=>example.map((x,k)=>k===2?org||'org':k===8&&i?'N/A':x));
 const linked=ties([...changes,...more]);
 assert.equal(linked.get('org|123').length,2);assert.equal(linked.size,2);
 assert.deepEqual(filter(changes,{order:'low'})[0],changes[1]);
});
test('spreadsheet protection keeps signed numeric cents usable',()=>{
 assert.equal(toCsv([['=formula',-200,'a"b']]),'"\'=formula","-200","a""b"\r\n');
});

import {valueLabel} from '../web/model.mjs';
test('one reference can span institutions and the bilingual search preserves partial matches',()=>{
 const rows=['dept1','dept2'].map((dept,i)=>['2025-2026-Q4','Azure',dept,'A',500,i?-100:100,600,'C-123','AA','ABC',null,'',[],null,'','École de Montréal']);
 assert.deepEqual(filter(rows,{query:'c-123 ecole montréal'}),rows);
 assert.deepEqual(filter(rows,{query:'123 abc',dept:'dept2'}),[rows[1]]);
 assert.deepEqual(rows.map(valueLabel),['Increase','Reduction']);
 assert.equal(valueLabel(['','','','A',1,0]),'No change');
 assert.equal(valueLabel(['','','','A',1,null]),'Change');
 assert.equal(valueLabel(['','','','C']),'Original contract');
});
