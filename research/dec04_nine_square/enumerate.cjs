const fs=require('fs');
const n=9, budget=2;
const triples=[],at=Array.from({length:n*n},()=>[]), pop=[0,1,1,2,1,2,2,3];
for(let d=1;d<n;d++)for(let x=0;x<n-d;x++)for(let y=0;y<n-d;y++){
 const row=[n*x+y,n*(x+d)+y,n*(x+d)+y+d];for(const v of row)at[v].push(triples.length);triples.push(row);
}
const start=Date.now(), cells=new Uint8Array(n*n).fill(7);
let nodes=0,unknown=false,witness=null,count=0;const supports=new Map();
const perm=[0,1,2,3,4,5,6,7].map(a=>Array.from({length:8},(_,b)=>Array.from({length:8},(_,c)=>{
 let out=[0,0,0],cost=2;
 for(let i=1;i<8;i*=2)if(a&i)for(let j=1;j<8;j*=2)if(b&j)for(let k=1;k<8;k*=2)if(c&k){
  if(i===j&&j===k)continue;
  let rain=+(i!==j&&j!==k&&k!==i);
  if(rain<cost){cost=rain;out=[0,0,0];}if(rain===cost){out[0]|=i;out[1]|=j;out[2]|=k;}
 }
 return [cost,...out];
})));
function visit(domains){
 nodes++;
 let mc;
 do{
  let changed=false,forced=0;
  for(const [a,b,c] of triples){const cnt=perm[domains[a]][domains[b]][domains[c]][0];if(cnt>1)return false;forced+=cnt;}
  if(forced>budget)return false;
  const hard=forced===budget;
  for(const tr of triples){const [a,b,c]=tr, masks=[domains[a],domains[b],domains[c]];
   const p=perm[masks[0]][masks[1]][masks[2]];
   if(p[0]===2)return false;
   if(hard){
    for(let i=0;i<3;i++)if(p[i+1]!==masks[i]){domains[tr[i]]=p[i+1];changed=true;}
   }else{
    for(let i=0;i<3;i++){const u=masks[(i+1)%3],v=masks[(i+2)%3];if(u===v&&pop[u]===1&&(domains[tr[i]]&u)){domains[tr[i]]^=u;changed=true;if(domains[tr[i]]===0)return false;}}
   }
  }
  mc=changed;
 }while(mc);
 let best=-1,chosen=-1;
 for(let k=0;k<domains.length;k++)if(pop[domains[k]]>1){
   let score=100*(3-pop[domains[k]])+at[k].length;
   for(const j of at[k])for(const v of triples[j])if(v!==k&&pop[domains[v]]===1)score+=4;
   if(score>best){best=score;chosen=k;}
 }
 if(chosen<0){const hit=[];for(let j=0;j<triples.length;j++){const color=triples[j].map(i=>domains[i]);if(new Set(color).size===3)hit.push(j);}if(hit.length>budget)throw Error('budget');count++;const k=hit.join(',');supports.set(k,(supports.get(k)||0)+1);return false;}
 let used=0;for(const v of domains)if(pop[v]===1)used|=v;
 let fresh=false;
 for(let b=1;b<8;b*=2)if(domains[chosen]&b){
  // Only unused colors with identical membership in all domains are interchangeable.
  if(used===0&&fresh)continue;
  if(used===0)fresh=true;
  const next=domains.slice();next[chosen]=b;
  if(visit(next))return true;if(unknown)return false;
 }
 return false;
}
let ans=visit(cells);
console.log(n,budget,ans,unknown,nodes,Date.now()-start);
console.log({count,pairs:supports.size,unknown});fs.writeFileSync(require('path').join(__dirname,'recomputed.json'), JSON.stringify({n,budget,nodes,unknown,count,supports:Array.from(supports)}));
