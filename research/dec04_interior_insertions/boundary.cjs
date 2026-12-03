// Find disjoint certificates on the difficult lower-left shell.
const fs=require('node:fs'),path=require('node:path');
const rows=JSON.parse(fs.readFileSync(path.join(__dirname,'paper20.json'))).rows;
const varId=new Int16Array(441).fill(-1), old=new Int16Array(441).fill(-1);
let nv=0;
for(let x=0;x<21;x++)for(let y=0;y<21;y++){
  if(x===20||y===0)varId[x*21+y]=nv++;
  else old[x*21+y]=20*x+y-1;
}
const rules=[];
for(let d=1;d<=20;d++)for(let x=0;x+d<=20;x++)for(let y=0;y+d<=20;y++){
  const edge=[x*21+y,(x+d)*21+y,(x+d)*21+y+d];
  const outside=edge.filter(z=>varId[z]>=0).map(z=>varId[z]);
  const support=edge.filter(z=>old[z]>=0).map(z=>old[z]);
  if(!outside.length)continue;
  for(let c=0;c<3;c++) if(support.every(i=>rows[Math.floor(i/20)][i%20]===c))
    rules.push({outside,support,b:1<<c});
}
function impossible(allow){
  const active=rules.filter(r=>r.support.every(i=>allow[i]));
  function solve(dom){
    while(true){
      let changed=false,best=-1,bestScore=-1;
      const scores=new Uint16Array(nv);
      for(const {outside,b} of active){
        let free=0,last=-1,sat=false;
        for(const i of outside){
          if(!(dom[i]&b)){sat=true;break;}
          if(dom[i]!==b){free++;last=i;}
        }
        if(sat)continue;
        if(!free)return false;
        if(free===1){dom[last]&=~b;changed=true;}
        else for(const i of outside)if(dom[i]!==b)scores[i]+=6-free;
      }
      if(changed)continue;
      for(let i=0;i<nv;i++)if(scores[i]){
        const score=scores[i]*(dom[i]===7?1:2);
        if(score>bestScore){bestScore=score;best=i;}
      }
      if(best<0)return true;
      for(const b of [1,2,4])if(dom[best]&b){
        const next=dom.slice();next[best]=b;if(solve(next))return true;
      }
      return false;
    }
  }
  return !solve(new Uint8Array(nv).fill(7));
}
let randomState=119813;
function random(){randomState^=randomState<<13;randomState^=randomState>>>17;randomState^=randomState<<5;return (randomState>>>0)/4294967296;}
const found=[];
let best=[];
for(let trial=0;trial<Number(process.argv[2]||16);trial++){
  const used=new Uint8Array(400), pack=[];
  for(let j=0;j<10;j++){
    const allow=used.map(x=>1-x);
    if(!impossible(allow))break;
    const order=Array.from({length:400},(_,i)=>i).sort((a,b)=>a-b);
    for(let i=399;i>0;i--){const k=Math.floor(random()*(i+1));[order[i],order[k]]=[order[k],order[i]];}
    for(const i of order)if(allow[i]){allow[i]=0;if(!impossible(allow))allow[i]=1;}
    const support=order.filter(i=>allow[i]).sort((a,b)=>a-b);
    pack.push(support);for(const i of support)used[i]=1;
  }
  found.push(pack.length);
  if(pack.length>best.length){best=pack;fs.writeFileSync(process.argv[3]||'boundary.json',JSON.stringify(best)+'\n');}
}
console.log(JSON.stringify({best:best.length,found}));
