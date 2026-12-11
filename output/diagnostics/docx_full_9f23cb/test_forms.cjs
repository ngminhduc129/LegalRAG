const fs=require('fs'),vm=require('vm'),assert=require('assert'),path=require('path');
const base='output/annotations/dev95_docx_v2', loc='output/diagnostics/docx_full_9f23cb';
function load(person,stage){
 const p=path.join(base,stage===1?'01_phat_truoc':'02_dieu_phoi_giu','nguoi_'+person+'.html');
 const script=fs.readFileSync(p,'utf8').split('<script>')[1].split('</script>')[0];
 const els={},storage=new Map();function elem(){return {set id(v){els[v]=this},append(){},replaceChildren(){},click(){},value:''}}
 const ctx={document:{getElementById:id=>els[id]??=elem(),createElement:elem},localStorage:{getItem:k=>storage.get(k),setItem:(k,v)=>storage.set(k,v)},confirm:()=>true,Blob,URL,setTimeout:()=>{},console};
 vm.createContext(ctx);const run=s=>vm.runInContext(s,ctx);
 run(script); return {run,els};
}
for (const person of ['A','B']){
 const first=load(person,1);const d=first.run('d');assert.equal(d.order.length,95);
 for(const q of Object.values(d.items)){assert.deepEqual(Object.keys(q),['question','sources']);assert.equal(q.sources.length,5)}
 first.els.finish.onclick();assert(!first.run('state.final'));
 first.run("for(const id of d.order)state.rows[id]={evidence:'Đủ',expected:'fixture',basis:'S1 fixture'}");
 first.els.finish.onclick();const data=first.run('JSON.stringify(state)');assert(JSON.parse(data).final);
 const second=load(person,2);assert(!second.els['field-benchmark']);
 second.run('state.prior='+data+';render()');assert(second.els['field-benchmark']);assert(!second.els['field-correct']);
 second.run("for(const id of d.order)state.rows[id]={benchmark:'fixture',locked:true,correct:'Đúng',full:'Đủ ý',screenCorrect:'Đúng',screenFull:'Đủ ý',cause:'Không thấy lỗi',why:'fixture'};render()");
 assert(second.els['field-correct']);second.els.finish.onclick();assert(second.run('state.final'));
 fs.writeFileSync(path.join(loc,'synthetic_'+person+'1.json'),data);
 fs.writeFileSync(path.join(loc,'synthetic_'+person+'2.json'),second.run('JSON.stringify(state)'));
}

