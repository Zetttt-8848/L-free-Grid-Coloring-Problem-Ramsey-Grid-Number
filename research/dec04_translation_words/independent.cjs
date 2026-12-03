// Independent test by exact clique search on (row position, final palette) pairs.
// Directly count monochromatic physical triples for every candidate pair of row words.
const n=Number(process.argv[4]||21), top=(1<<n)-1, perms=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
const four=[],five=[];
function choose(n,k,start,mask,out){if(!k){out.push(mask);return;}for(let x=start;x<=n-k;x++)choose(n,k-1,x+1,mask|(1<<x),out);}
choose(n,4,0,0,four);choose(n,5,0,0,five);
const pc=new Uint8Array(top+1), dist=new Uint32Array(top+1);
for(let m=1;m<=top;m++){
    const low=m&-m, x=31-Math.clz32(low), rest=m^low;
    pc[m]=pc[rest]+1;
    dist[m]=dist[rest]|(rest>>>x);
}
const allowed4=new Uint8Array(1<<n),allowed5=new Uint8Array(1<<n);
function allSubsets(sets,memo){
  for(const m of sets){
    const s=top^dist[m];let sub=s;
    do{memo[sub]=1;sub=(sub-1)&s;}while(sub!==s);
  }
}
allSubsets(four,allowed4);allSubsets(five,allowed5);
for(let m=1;m<=top;m++)if(pc[m]>=Math.ceil(n/3)&&allowed5[dist[m]])throw Error('five rows can share the largest color');
const delta=Array.from({length:6},()=>new Int32Array(6));
let tested=0,nodes=0,largest=0;
const sample=Number(process.argv[2]||1000000), target=Number(process.argv[3]||10);
const path=[[0,0]];let answer=null;
function clique(rows,left,count){
    nodes++;
    if(count>largest)largest=count;
    if(!left){answer=path.map(p=>p.slice());return true;}
    let possible=rows[0]|rows[1]|rows[2]|rows[3]|rows[4]|rows[5];
    while(pc[possible]>=left){
        const bit=possible&-possible,x=31-Math.clz32(bit);
        possible^=bit;
        for(let i=0;i<6;i++)if(rows[i]&bit){
            const next=new Int32Array(6);
            for(let j=0;j<6;j++)next[j]=rows[j]&possible&(delta[i][j]<<x);
            path.push([x,i]);const succeeds=clique(next,left-1,count+1);path.pop();
            if(succeeds)return true;
        }
    }
    return false;
}
function test(a,b,c){
    const word=Array.from({length:n},(_,y)=>a&(1<<y)?0:b&(1<<y)?1:2);
    for(let i=0;i<6;i++)for(let j=0;j<6;j++){
        let valid=0;
        for(let d=1;d<n;d++){
            let ok=true;
            for(let y=0;y+d<n;y++){
                const x=perms[i][word[y]],t=perms[j][word[y]];
                if(x===t&&x===perms[j][word[y+d]]){ok=false;break;}
            }
            if(ok)valid|=1<<d;
        }
        delta[i][j]=valid;
    }
    if(clique(delta[0],target-1,1)){
        if(target===10)throw Error('found ten palette-related rows');
        const rows=answer.map(([x,i])=>[x,word.map(c=>perms[i][c])]);
        console.log(JSON.stringify({word,rows}));
        process.exit(0);
    }
    tested++;
}
// Fix the source word's labels by ordering classes from largest to smallest.
for(let a=1;a<top && tested<sample;a++){
    if(pc[a]<Math.ceil(n/3) || !allowed4[dist[a]])continue;
    const rest=top^a;
    for(let b=rest;b && tested<sample;b=(b-1)&rest){
        const c=rest^b;if(!c||pc[b]>pc[a]||pc[c]>pc[b])continue;
        if((pc[a]===pc[b]&&a>=b)||(pc[b]===pc[c]&&b>=c))continue;
        if(allowed4[dist[b]]&&allowed4[dist[c]])test(a,b,c);
    }
}
console.log(JSON.stringify({tested,nodes,largestVisited:largest}));
