// Recognize ternary row words admitting four disjoint translates of each color class.
const n=Number(process.argv[3]||21), full=2**n-1;
function pop(x){let k=0;while(x){x&=x-1;k++}return k;}
function delta(x){let d=0;for(let t=1;t<n;t++)if(x&(x>>>t))d|=1<<(t-1);return d;}
const four=new Map();
for(let u=1;u<n;u++)for(let v=u+1;v<n;v++)for(let w=v+1;w<n;w++){
    let m=1|1<<u|1<<v|1<<w,d=delta(m);four.set(d,m);
}
const difference=[...four.keys()], admissible=new Uint8Array(1<<n);
const cache=new Map(),bySize=Array.from({length:n+1},()=>[]);
for(let m=1;m<=full;m++){
    const d=delta(m);
    if(!cache.has(d))cache.set(d,difference.some(t=>(t&d)===0));
    if(cache.get(d)){admissible[m]=1;bySize[pop(m)].push(m);}
}
let count=0,classes={};const words=[];
for(let k=Math.ceil(n/3);k<=n;k++)for(const a of bySize[k]){
    const rest=full^a;
    for(let b=rest;b;b=(b-1)&rest){
        const c=rest^b;
        if(!(c&&admissible[b]&&admissible[c]))continue;
        const h=pop(b),j=n-k-h;
        if(h>k||j>h||(k===h&&a>b)||(j===h&&b>c))continue;
        count++;const key=[k,h,j].join(',');classes[key]=(classes[key]||0)+1;
        words.push([a,b,c]);
    }
}
console.log(JSON.stringify({maskCounts:bySize.map(v=>v.length),count,classes,examples:words.slice(0,4)}));
if(process.argv[2])require('node:fs').writeFileSync(process.argv[2],JSON.stringify(words)+'\n');
