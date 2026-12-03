// Exact Hamming-ball search. The first changed vertex partitions each target family.
const fs=require('node:fs'),path=require('node:path');
const filename=process.argv[4]||'search3';
if(!['search','search2','search3'].includes(filename))throw Error('Unknown board');
const seed=JSON.parse(fs.readFileSync(path.join(__dirname,'../dec04_interior_insertions',filename+'.json'))).witness.rows;
const n=seed.length, colors=Int8Array.from(seed.flat()), edges=[], incidence=Array.from({length:n*n},()=>[]);
for(let x=0;x<n;x++)for(let y=0;y<n;y++)for(let d=1;x+d<n&&y+d<n;d++){
  const e=[n*x+y,n*(x+d)+y,n*(x+d)+y+d];
  for(const p of e)incidence[p].push(edges.length);edges.push(e);
}
const dirty=[],positions=new Int32Array(edges.length).fill(-1), locked=new Uint8Array(n*n);
const depth=Number(process.argv[2]||18), cap=Number(process.argv[3]||16000000);
let nodes=0, limit=false;
function update(e){
  const [a,b,c]=edges[e],active=colors[a]===colors[b]&&colors[b]===colors[c],i=positions[e];
  if(active&&i<0){positions[e]=dirty.length;dirty.push(e);}
  else if(!active&&i>=0){const last=dirty.pop();if(i<dirty.length){positions[last]=i;dirty[i]=last;}positions[e]=-1;}
}
function set(p,c){colors[p]=c;for(const e of incidence[p])update(e);}
for(let e=0;e<edges.length;e++)update(e);
const marks=new Uint32Array(n*n);
function search(k){
  if(++nodes>cap){limit=true;return false;}
  if(!dirty.length)return true;
  if(k===0)return false;
  let selected=null,best=4,pack=0;
  for(const e of dirty){
    let nFree=0,intersects=false;
    for(const p of edges[e])if(!locked[p]){nFree++;if(marks[p]===nodes)intersects=true;}
    if(nFree===0)return false;
    if(nFree<best){selected=edges[e];best=nFree;}
    if(!intersects){pack++;if(pack>k)return false;for(const p of edges[e])if(!locked[p])marks[p]=nodes;}
  }
  const tried=[];
  for(const p of selected)if(!locked[p]){
    locked[p]=1;tried.push(p);const old=colors[p];
    for(let c=0;c<3;c++)if(c!==old){
      set(p,c);if(search(k-1))return true;if(limit)return false;
    }
    set(p,old);
  }
  for(const p of tried)locked[p]=0;
  return false;
}
const sat=search(depth);
const result={depth,cap,nodes,status:sat?'WITNESS':limit?'CUTOFF':'EXHAUSTED'};
if(sat)result.board=Array.from(colors);
console.log(JSON.stringify(result));
