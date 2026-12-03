"use strict";
const side = 21, modulus = 26;
const edges = [], projected = new Set();
const cellBit = [], incident = [];
function residue(v) { return (Math.floor(v/side) + 3*(v%side)) % modulus; }

for (let v=0; v<side*side; ++v) {
    cellBit.push(1n<<BigInt(v));
    incident.push([]);
}
for (let gap=1; gap<side; ++gap) {
    for (let x=0; x+gap<side; ++x) for (let y=0; y+gap<side; ++y) {
        const v=side*x+y;
        const edge=[v, v+side*gap, v+(side+1)*gap];
        for (const u of edge) incident[u].push(edges.length);
        edges.push(edge);
        projected.add([...new Set(edge.map(residue))].sort((a,b)=>a-b).join(","));
    }
}

const restrictions=Array.from({length:modulus},()=>[]);
for (const key of projected) {
    const e=key.split(",").map(Number);
    for (const v of e) {
        let other=0;
        for (const w of e) if (w!==v) other |= 1<<w;
        restrictions[v].push(other);
    }
}
const layers=Array.from({length:modulus+1},()=>[]);
function enumerate(v,mask,size) {
    if (v===modulus) {
        layers[size].push(mask);
        return;
    }
    enumerate(v+1,mask,size);
    if (restrictions[v].every(s=>(s&mask)!==s))
        enumerate(v+1,mask|(1<<v),size+1);
}
enumerate(0,0,0);
if (edges.length!==2870 || projected.size!==311 || layers.slice(7).some(a=>a.length))
    throw Error("Incorrect geometry or independence number");

const cache=new Map();
function forbidden(mask) {
    if (cache.has(mask)) return cache.get(mask);
    const fixed=cellBit.map((_,v)=>!!(mask&(1<<residue(v))));
    let bits=0n;
    for (const [x,y,z] of edges) {
        if (fixed[x] && fixed[y]) bits |= cellBit[z];
        if (fixed[x] && fixed[z]) bits |= cellBit[y];
        if (fixed[y] && fixed[z]) bits |= cellBit[x];
    }
    cache.set(mask,bits);
    return bits;
}

function conflicts(A,B,C) {
    const dom=Uint8Array.from(cellBit,(_,v)=>{
        const r=1<<residue(v);
        if (r&A) return 1;
        if (r&B) return 2;
        if (r&C) return 4;
        return 7;
    });
    const work=edges.map((_,i)=>i);
    while (work.length) {
        const e=edges[work.pop()];
        for (let i=0; i<3; ++i) {
            const v=e[i], p=dom[e[(i+1)%3]], q=dom[e[(i+2)%3]];
            if (p!==q || (p&(p-1))!==0 || !(dom[v]&p)) continue;
            dom[v] &= ~p;
            if (!dom[v]) return true;
            for (const j of incident[v]) work.push(j);
        }
    }
    return false;
}

function classify(a,b,c) {
    let total=0, survivors=0;
    const right=layers[c].map(mask=>[mask,forbidden(mask)]);
    for (const A of layers[a]) for (const B of layers[b]) {
        if ((A&B) || (a===b && A>=B)) continue;
        const occupied=A|B, double=forbidden(A)&forbidden(B);
        for (const [C,bad] of right) {
            if ((occupied&C) || (b===c && B>=C)) continue;
            ++total;
            if ((double&bad)!==0n) continue;
            ++survivors;
            if (!conflicts(A,B,C)) throw Error("Unresolved template");
        }
    }
    console.log(a,b,c,total,survivors);
    return [total,survivors].join(",");
}
console.log("Independent subsets by cardinality",layers.slice(0,8).map(x=>x.length).join(","));
if (classify(6,6,4)!=="41288117,84" || classify(6,5,5)!=="229514757,0")
    throw Error("Template mismatch");
