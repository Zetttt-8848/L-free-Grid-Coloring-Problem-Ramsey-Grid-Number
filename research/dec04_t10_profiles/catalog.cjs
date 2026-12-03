/** Enumerate the palette classes with zero, one or two prescribed rainbows on T10. */
const fs = require("fs");
const path = require("path");
const target = Number(process.argv[2] ?? 2);
if (![0, 1, 2].includes(target)) throw Error("Expected a rainbow count from 0 to 2");

const cell = (x, y) => x * (x + 1) / 2 + y;
const edges = [];
const incident = Array.from({length: 45}, () => []);
const edgeIds = new Map();
for (let x = 0; x <= 8; x++) {
  for (let y = 0; y <= x; y++) {
    for (let h = 1; x + h <= 8; h++) {
      const triple = [cell(x, y), cell(x + h, y), cell(x + h, y + h)];
      for (const v of triple) incident[v].push(edges.length);
      edgeIds.set(triple.join(","), edges.length);
      edges.push(triple);
    }
  }
}

// For every triple of domains, tabulate colors supported by at least one
// two-color or rainbow completion. Each domain occupies three bits.
const pop = [0,1,1,2,1,2,2,3];
const tables = Array.from({length: 2}, () => new Uint16Array(512));
for (let a = 1; a < 8; a++) for (let b = 1; b < 8; b++) for (let c = 1; c < 8; c++) {
  const domain = a + 8*b + 64*c;
  for (const i of [1,2,4]) for (const j of [1,2,4]) for (const k of [1,2,4]) {
    if ((a&i) && (b&j) && (c&k)) {
      const colors = pop[i|j|k];
      if (colors >= 2) tables[colors-2][domain] |= i + 8*j + 64*k;
    }
  }
}

let nodes = 0;
const rainbow = new Uint8Array(120);
function count(domains) {
  nodes++;
  let changed;
  do {
    changed = false;
    for (let t=0; t<edges.length; t++) {
      const [a,b,c] = edges[t];
      const masks = tables[rainbow[t]][domains[a]+8*domains[b]+64*domains[c]];
      if (!masks) return 0;
      const va=masks&7, vb=(masks>>3)&7, vc=masks>>6;
      if (va!==domains[a] || vb!==domains[b] || vc!==domains[c]) changed=true;
      domains[a]=va;
      domains[b]=vb;
      domains[c]=vc;
    }
  } while (changed);

  let choice=-1, highest=-Infinity;
  for (let i=0; i<domains.length; i++) {
    if (pop[domains[i]]===1) continue;
    let priority=-10000*pop[domains[i]] + incident[i].length;
    for (const t of incident[i]) {
      const [a,b,c]=edges[t];
      const freedom=pop[domains[a]]+pop[domains[b]]+pop[domains[c]];
      priority += freedom<=5 ? 40 : freedom===6 ? 12 : freedom===7 ? 3 : 0;
    }
    if (priority>highest) { highest=priority; choice=i; }
  }
  if (choice<0) return 1;
  let sum=0;
  for (const color of [1,2,4]) {
    if (domains[choice]&color) {
      const child=domains.slice();
      child[choice]=color;
      sum+=count(child);
    }
  }
  return sum;
}

const permutations=[[0,1,2],[0,2,1],[1,0,2],[1,2,0],[2,0,1],[2,1,0]];
const image=permutations.map(perm => {
  const cells=[];
  for (let x=0; x<=8; x++) for (let y=0; y<=x; y++) {
    const bary=[x-y,y,8-x];
    cells.push(cell(bary[perm[0]]+bary[perm[1]],bary[perm[1]]));
  }
  return edges.map(e => edgeIds.get(e.map(v=>cells[v]).sort((a,b)=>a-b).join(",")));
});

const found=[];
let tested=0, cases=0, words=0;
if (target===0) {
  const domains=new Uint8Array(45).fill(7);
  domains[0]=1;
  if (count(domains)!==0) throw Error("Unexpected zero-rainbow word");
  tested=cases=1;
} else {
  for (let i=0; i<120; i++) {
    for (let j=target===1 ? i : i+1; j<(target===1 ? i+1 : 120); j++) {
      const orbit=new Set(image.map(p=>Math.min(p[i],p[j])*120+Math.max(p[i],p[j])));
      if (Math.min(...orbit)!==i*120+j) continue;
      tested++;
      cases+=orbit.size;
      rainbow[i]=rainbow[j]=1;
      const domains=new Uint8Array(45).fill(7);
      for (let l=0; l<3; l++) domains[edges[i][l]]=1<<l;
      const ways=count(domains);
      rainbow[i]=rainbow[j]=0;
      if (ways) {
        words+=ways*orbit.size;
        for (const code of orbit) found.push([Math.floor(code/120),code%120,ways]);
      }
    }
  }
  const table=JSON.parse(fs.readFileSync(path.join(__dirname,"supports.json"),"utf8"))[target-1];
  found.sort((a,b)=>a[0]-b[0] || a[1]-b[1]);
  if (JSON.stringify(found)!==JSON.stringify(table)) throw Error("Catalog mismatch");
  if (words!==[0,12,1182][target] || cases!==[0,120,7140][target]) throw Error("Counts");
}
console.log(JSON.stringify({target,tested,cases,words,nodes,supports:found.length}));
