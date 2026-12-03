// Discover physical obstruction supports for every monotone row/column insertion.
const fs=require('node:fs');
const path=require('node:path');
const source=JSON.parse(fs.readFileSync(path.join(__dirname,'paper20.json'))).rows;
const n=21, edges=[], triples=new Map(), oldBits=Array.from({length:400},(_,i)=>1n<<BigInt(i));
let seed=727229;
function rand(){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return (seed>>>0)/4294967296;}
for(let y=0;y<n;y++)for(let x=0;x<n;x++)for(let d=1;x+d<n&&y+d<n;d++)
  edges.push([x*n+y,(x+d)*n+y,(x+d)*n+y+d]);
function supportSize(bits){let k=0;while(bits){bits&=bits-1n;k++;}return k;}
function members(bits){const a=[];for(let i=0;i<400;i++)if(bits&oldBits[i])a.push(i);return a;}
function initial(row,col){
  const old=new Int16Array(441).fill(-1);
  for(let i=0;i<20;i++)for(let j=0;j<20;j++)old[(i+(i>=row))*n+j+(j>=col)]=20*i+j;
  return old;
}
function conflicts(old,banned,keep,order){
  const domain=new Uint8Array(441).fill(7), reason=Array(1323).fill(0n), fixed=Array(441).fill(0n);
  for(let x=0;x<441;x++){const i=old[x];if(i<0||(oldBits[i]&banned)||rand()>keep)continue;
    const c=source[Math.floor(i/20)][i%20];domain[x]=1<<c;fixed[x]=oldBits[i];
    for(let k=0;k<3;k++)if(c!==k)reason[3*x+k]=oldBits[i];}
  const found = new Set();
  for(let pass=0;pass<6;pass++){
    let changed=false;
    for(const idx of order){
      const tri=edges[idx];
      for(let j=0;j<3;j++){
        const a=tri[j], b=tri[(j+1)%3], c=tri[(j+2)%3], t=domain[a];
        if(domain[b]!==t || t===7 || t===3 || t===5 || t===6 || !(domain[c]&t))continue;
        const why=fixed[a]|fixed[b];
        if(domain[c]===t){found.add(why|fixed[c]);continue;}
        domain[c]&=~t;
        const k=t===1?0:t===2?1:2;
        reason[c*3+k]=why;changed=true;
        if(domain[c]===1||domain[c]===2||domain[c]===4)fixed[c]=reason[3*c]|reason[3*c+1]|reason[3*c+2];
      }
    }
    if(!changed)break;
  }
  return found;
}
const order=Array.from({length:edges.length},(_,i)=>i);
function shuffle(a){for(let i=a.length-1;i>0;i--){const j=Math.floor(rand()*(i+1));[a[i],a[j]]=[a[j],a[i]];}}
function disjoint(cores){
  let used=0n;const chosen=[];
  for(const z of cores)if(!(z.bits&used)){used|=z.bits;chosen.push(z);}
  return {used,chosen};
}
const results=[];
const lo=Number(process.argv[2]||0),hi=Number(process.argv[3]||441), effort=Number(process.argv[4]||4);
for(let pair=lo;pair<hi;pair++){
  const row=Math.floor(pair/21),col=pair%21,old=initial(row,col);
  const cores=new Map();let best=[];
  for(let run=0;run<effort;run++){
    shuffle(order);
    let used=0n,chosen=[];
    for(let round=0;round<8;round++){
      const raw=conflicts(old,used,run%3===1&&round===0?0.84:1,order);
      for(const bits of raw)if(!cores.has(bits))cores.set(bits,{bits,size:supportSize(bits)});
      const temp=Array.from(cores.values()).filter(z=>!(z.bits&used));
      for(const z of temp)z.priority=z.size+rand()*(run===0?0.99:2.5);
      temp.sort((a,b)=>a.priority-b.priority);
      const {chosen:extra,used:more}=disjoint(temp);
      if(!extra.length)break;
      chosen.push(...extra);used|=more;
    }
    if(chosen.length>best.length)best=chosen;
  }
  results.push({row,col,packing:best.map(z=>members(z.bits))});
}
fs.writeFileSync(process.argv[5]||'packings.json',JSON.stringify(results)+'\n');
console.log(JSON.stringify(results.map(v=>v.packing.length).sort((a,b)=>a-b).slice(0,25)));
