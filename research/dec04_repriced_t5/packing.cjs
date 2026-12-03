const fs = require('fs');
const path = require('path');
const vm = require('vm');
const crypto = require('crypto');
const src = fs.readFileSync(path.join(__dirname,'..','dec04_ten_cells','search.cjs'),'utf8').replace(/\r\n/g,'\n');
if (crypto.createHash('sha256').update(src).digest('hex') !== 'ce9288c4abed81384c705740e0e9d7891b87d76c1230e2527dd45a60fc084960') throw Error('source digest');
const allRows = vm.runInNewContext(src+'\nweights;', {require,process,console});
if(process.argv.includes('--discovery-input'))fs.writeFileSync(path.join(process.argv[2],'rows.json'),JSON.stringify(allRows));
const cert = JSON.parse(fs.readFileSync(path.join(__dirname,'packing.json')));
const prices = new Map(cert.cover);
if (prices.size !== cert.cover.length) throw Error('duplicate prices');
for (const [id,value] of prices) {
  if(!Number.isSafeInteger(id)||!Number.isSafeInteger(value)||value<0||id<0||id>=847756) throw Error('price');
}
for (const [value,edges] of allRows) {
  if(edges.reduce((s,e)=>s+(prices.get(e)||0),0)<value) throw Error('uncovered row');
}
const used=new Set(), chosen=[];
let gain=0;
for(const i of cert.selected_rows){
  const [value,edges]=allRows[i];
  if(edges.some(e=>used.has(e)))throw Error('overlapping triangles');
  edges.forEach(e=>used.add(e));chosen.push(edges);gain+=value;
}
const cost=[...prices.values()].reduce((a,b)=>a+b,0);
if(cost!==31158009707 || gain!==27551732795)throw Error('certificate total mismatch');
fs.writeFileSync(path.join(process.argv[2],'selected.json'),JSON.stringify(chosen));
console.log(JSON.stringify({selected:chosen.length,gain,cover:cost,margin:gain-1699821800418,
minimum_remaining_deficit:1699821800418-cost,denominator:16}));
