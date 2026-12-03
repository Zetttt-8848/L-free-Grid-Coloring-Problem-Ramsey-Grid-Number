// How many rows of a proper square can lie in the orbit of one word?
const fs=require('node:fs'),n=Number(process.argv[4]||21);
const words=JSON.parse(fs.readFileSync(process.argv[2]||'feasible.json'));
const q=Number(process.argv[3]||12);
if(![10,11,12].includes(q))throw Error('Unsupported orbit size');
const pairs=[];
for(let u=0;u<n;u++)for(let v=u+1;v<n;v++)pairs.push((1<<u)|(1<<v));
function del(a){let d=0;for(let j=1;j<n;j++)if(a&(a>>>j))d|=1<<(j-1);return d;}
const groups=new Map();
for(const w of words){
 const d=del(w[0]);if(!groups.has(d))groups.set(d,[]);groups.get(d).push(w);
}
const all=[];
for(let u=0;u<n;u++)for(let v=u+1;v<n;v++)for(let w=v+1;w<n;w++)for(let z=w+1;z<n;z++)
  all.push((1<<u)|(1<<v)|(1<<w)|(1<<z));
const ds=all.map(del), active=[];
const triples=[];
for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)for(let k=j+1;k<n;k++)
    triples.push((1<<i)|(1<<j)|(1<<k));
const tripD=triples.map(del);
for(const [d,ws] of groups){
 const sets=all.filter((m,i)=>!(d&ds[i]));
 const small=triples.filter((m,i)=>!(d&tripD[i]));
 if(q===12)for(let i=0;i<sets.length;i++)for(let j=i+1;j<sets.length;j++)
   if(!(sets[i]&sets[j]))for(let k=j+1;k<sets.length;k++)
    if(!(sets[k]&(sets[i]|sets[j])))active.push([d,ws,[sets[i],sets[j],sets[k]]]);
 if(q===11)for(let i=0;i<sets.length;i++)for(let j=i+1;j<sets.length;j++)
   if(!(sets[i]&sets[j]))for(const k of small)
    if(!(k&(sets[i]|sets[j])))active.push([d,ws,[sets[i],sets[j],k]]);
 if(q===10){
   for(let i=0;i<sets.length;i++)for(let j=i+1;j<sets.length;j++)if(!(sets[i]&sets[j]))
    for(const p of pairs)if(!(p&(sets[i]|sets[j]))&&!(d&del(p)))active.push([d,ws,[sets[i],sets[j],p]]);
   for(const m of sets)for(let j=0;j<small.length;j++)if(!(m&small[j]))
    for(let k=j+1;k<small.length;k++)if(!(small[k]&(m|small[j])))active.push([d,ws,[m,small[j],small[k]]]);
 }
}
const perms=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]],hist={};
let cases=0,good=0;const saved=[];
for(const [d,ws,ss] of active){
 const xs=[];for(let x=0;x<n;x++)for(let label=0;label<3;label++)if(ss[label]&(1<<x))xs.push([x,label]);
 for(const w of ws){
  cases++;
  const table=Array.from({length:q},()=>new Int8Array(q).fill(15));
  for(let i=0;i<q;i++)for(let j=i+1;j<q;j++){
    const gap=xs[j][0]-xs[i][0];
    const pa=perms.filter(p=>p[0]===xs[i][1]),pb=perms.filter(p=>p[0]===xs[j][1]);
    let allow=0;
    for(let a=0;a<2;a++)for(let b=0;b<2;b++){
      let ok=true;
      for(let c=0;c<3;c++){
        const t=pb[b].indexOf(pa[a][c]);
        if(w[c]&w[t]&(w[t]>>>gap)){ok=false;break;}
      }
      if(ok)allow|=1<<(2*a+b);
    }
    table[i][j]=allow;
  }
  function visit(i,mask){
    if(i===q)return true;
    for(let b=0;b<2;b++){
      let ok=true;for(let j=0;j<i;j++)if(!(table[j][i]&(1<<(2*((mask>>>j)&1)+b)))){ok=false;break;}
      if(ok&&visit(i+1,mask|(b<<i)))return true;
    }
    return false;
  }
  if(visit(0,0)){good++;if(saved.length<3)saved.push([w,ss]);}
 }
}
console.log(JSON.stringify({caps:groups.size,active:active.length,cases,good,examples:saved}));
