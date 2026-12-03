const fs = require("fs"), dir="./";
function load(name, T) {const b=fs.readFileSync(dir+name+".bin");return new T(b.buffer,b.byteOffset,b.length/T.BYTES_PER_ELEMENT);}
const ids=load("ids",Int32Array), w=load("wt",Int32Array), r=load("res",Float64Array), j=load("j",Float64Array),t=load("theta",Int32Array),end=load("end",Int32Array);
let margin=-4631663495299;
let state=92717;
function rand(){state=(Math.imul(1664525,state)+1013904223)>>>0;return state/4294967296;}
const ord=Int32Array.from(t.keys());
const hard=(x)=>Math.max(0,x);
const total=()=>{let a=0,b=0;for(let k=0;k<t.length;k++)a+=t[k]*j[k];for(const x of r)b+=hard(x);return a-b-19861601462448;};
let best=total();

for(let pass=0;pass<Number(process.argv[2]||10);pass++){
 const width=[200000000,100000000,60000000,30000000,15000000,7000000,3000000,1000000,300000,50000,0][Math.min(10,Math.floor(pass/3))];
 function ramp(z){if(!width||z>=width)return hard(z);if(z<=-width)return 0;return (z+width)*(z+width)/(4*width);}
 for(let i=ord.length-1;i>0;--i){let q=Math.floor(rand()*(i+1));[ord[i],ord[q]]=[ord[q],ord[i]];}
 let gain=0,changed=0;
 for(const a of ord){
  let first=end[a],last=end[a+1], old=t[a], low=0,hi=256;
  // Discrete derivative from coefficient k to k+1, monotone decreasing.
  while(low<hi){
   const k=(low+hi)>>1,d=k-old;let delta=j[a];
   for(let u=first;u<last;u++){
    let v=r[ids[u]]+d*w[u],v2=v+w[u];
    if(v>=width)delta-=w[u];else if(v2> -width)delta-=ramp(v2)-ramp(v);
   }
   if(delta>0)low=k+1;
   else hi=k;
  }
  const d=low-old;if(!d)continue;
  let delta=j[a]*d;
  for(let u=first;u<last;u++){const b=ids[u],ov=r[b],nv=ov+d*w[u];delta-=Math.max(0,nv)-Math.max(0,ov);r[b]=nv;}

  gain+=delta;t[a]=low;changed++;
 }
 margin+=gain;
 console.log(JSON.stringify({pass:pass+1,gain,margin,changed}));
 if(margin!==total())throw Error('mismatch');if(margin>best){best=margin;fs.writeFileSync(dir+'smooth_theta.bin',t);}
 if(!gain)break;
}
