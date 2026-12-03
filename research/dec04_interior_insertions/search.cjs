// Deterministic unrestricted three-color repair search from a row/column insertion.
const fs = require('node:fs');
const path = require('node:path');
const source = JSON.parse(fs.readFileSync(path.join(__dirname,'paper20.json'))).rows;
const n = 21;
const edges = [], incident = Array.from({length:n*n},()=>[]);
for (let d=1;d<n;d++) for (let x=0;x+d<n;x++) for (let y=0;y+d<n;y++) {
  const e = [x*n+y,(x+d)*n+y,(x+d)*n+y+d];
  for (const p of e) incident[p].push(edges.length);
  edges.push(e);
}

let state=Number(process.argv[2]||41027)>>>0;
const repeats=Number(process.argv[3]||32), steps=Number(process.argv[4]||160000);
const seed=state;
function random() {
  state^=state<<13; state^=state>>>17; state^=state<<5;
  return (state>>>0)/4294967296;
}
const choice = k=>Math.floor(k*random());
let best=Infinity, witness=null;
const summary=[];
for(let trial=0;trial<repeats && best>0;trial++){
  const row=choice(n), col=choice(n);
  const color=new Int8Array(n*n), weight=new Int32Array(edges.length).fill(1);
  const cost=new Int32Array(n*n*3), bad=[], index=new Int32Array(edges.length).fill(-1);
  for(let x=0;x<n;x++) for(let y=0;y<n;y++)
    color[x*n+y] = x===row||y===col ? choice(3) : source[x-(x>row)][y-(y>col)];
  function adjust(e,sign){
    const [a,b,c]=edges[e], ca=color[a], cb=color[b], cc=color[c], w=sign*weight[e];
    if(cb===cc) cost[3*a+cb]+=w;
    if(ca===cc) cost[3*b+ca]+=w;
    if(ca===cb) cost[3*c+ca]+=w;
  }
  function setBad(e){
    const [a,b,c]=edges[e], mono=color[a]===color[b] && color[b]===color[c];
    if(mono && index[e]<0){index[e]=bad.length;bad.push(e);}
    if(!mono && index[e]>=0){
      const i=index[e], last=bad.pop();
      if(i<bad.length){bad[i]=last;index[last]=i;}
      index[e]=-1;
    }
  }
  function change(p,c){
    for(const e of incident[p])adjust(e,-1);
    color[p]=c;
    for(const e of incident[p]){adjust(e,1);setBad(e);}
  }
  for(let e=0;e<edges.length;e++){adjust(e,1);setBad(e);}
  const initial=bad.length;
  let minimum=initial, bestAt=0, lastImprovement=0;
  for(let t=0;t<=steps;t++){
    if(bad.length<best){
      best=bad.length;
      witness={row,col,trial,step:t,rows:Array.from({length:n},(_,x)=>Array.from(color.slice(x*n,(x+1)*n)))};
      fs.writeFileSync(process.argv[5]||'candidate.json',JSON.stringify({seed,repeats,steps,best,witness,finished:summary})+'\n');
    }
    if(bad.length<minimum){minimum=bad.length;bestAt=t;lastImprovement=t;}
    if(bad.length===0||t===steps)break;
    const e=bad[choice(bad.length)], triple=edges[e];let cell=0,next=0,lowest=Infinity,ties=0;
    for(const p of triple) for(let c=0;c<3;c++)if(c!==color[p]){
      const d=cost[3*p+c]-cost[3*p+color[p]];
      if(d<lowest){lowest=d;ties=1;cell=p;next=c;}
      else if(d===lowest && random()<1/++ties){cell=p;next=c;}
    }
    if(lowest>=0 && random()<0.65){
      for(const f of bad){
        const [a,b,c]=edges[f], k=color[a]; weight[f]++;
        cost[3*a+k]++;cost[3*b+k]++;cost[3*c+k]++;
      }
    }
    if(random()<0.055){cell=triple[choice(3)];next=(color[cell]+1+choice(2))%3;}
    change(cell,next);
    if(t-lastImprovement>18000){
      lastImprovement=t;
      for(let e=0;e<edges.length;e++)if(weight[e]>1){
        adjust(e,-1);weight[e]=1+Math.floor((weight[e]-1)/3);adjust(e,1);
      }
    }
  }
  summary.push({row,col,initial,minimum,bestAt});
}
fs.writeFileSync(process.argv[5]||'candidate.json',JSON.stringify({seed,repeats,steps,best,witness,finished:summary})+'\n');
console.log(JSON.stringify({seed,trials:summary.length,best}));
