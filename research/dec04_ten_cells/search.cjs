const fs=require('fs'),r=process.argv[2]+'/';const buf=fs.readFileSync(r+'reg.bin'); const reg=new Float64Array(buf.buffer,buf.byteOffset,buf.length/8);
const pat=fs.readFileSync(r+'t5pat.bin'),n=137,off=[0,0];for(let d=1;d<n;d++)off.push(off[d]+(n-d)**2);
const count=pat.length/10, size=Math.ceil(count/32);
const masks=Array.from({length:10},()=>Array.from({length:16},()=>new Uint32Array(size)));
for(let i=0;i<count;i++)for(let e=0;e<10;e++)for(let m=1;m<16;m++)if(m&(1<<pat[i*10+e]))masks[e][m][i>>>5]|=(1<<(i&31));
const geom=[];
for(let x=0;x<4;x++)for(let y=0;y<=x;y++)for(let h=1;h<4-x;h++)geom.push([h,x,y]);
let weights=[],paid=0,stars=0,frustrated=0,raw=0;
for(let d=1;3*d<n;d++)for(let x=0;x+3*d<n;x++)for(let y=0;y+3*d<n;y++){
 stars++;const e=geom.map(([h,px,py])=>off[d*h]+(x+px*d)*(n-d*h)+y+py*d);
 const lists=[];for(let k=0;k<10;k++){let bits=0;for(let t=0;t<4;t++)if(reg[4*e[k]+t]===0)bits|=1<<t;
 if(bits!==15)lists.push(masks[k][bits]);}
 let OK=false;
 outer:for(let i=0;i<size;i++){let v=0xffffffff;for(const l of lists){v&=l[i];if(v===0)continue outer;}OK=true;break;}
 if(OK)continue;
 let best=Infinity;frustrated++;
 for(let i=0;i<count;i++){let sum=0;for(let k=0;k<10;k++){sum+=reg[4*e[k]+pat[i*10+k]];if(sum>=best)break;}if(sum<best)best=sum;}
 weights.push([best,e]);raw+=best;
}
weights.sort((a,b)=>b[0]-a[0]);let used=new Uint8Array(reg.length/4),chosen=[];
for(const [v,e] of weights)if(!e.some(i=>used[i])){for(const i of e)used[i]=1;paid+=v;chosen.push(e);}
console.log(JSON.stringify({stars,frustrated,raw,paid,selected:chosen.length}));
fs.writeFileSync(r+'t5chosen.json',JSON.stringify(chosen));
