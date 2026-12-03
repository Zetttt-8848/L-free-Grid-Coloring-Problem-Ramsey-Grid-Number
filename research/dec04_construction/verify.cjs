"use strict";
const fs = require("node:fs");
const zlib = require("node:zlib");
const crypto = require("node:crypto");

const proof = zlib.gunzipSync(fs.readFileSync(process.argv[2]));
let pos = 0;
let records = 0;
let nodes = 0;
let loops = 0;
const representatives = new Set();

function check(condition, message) {
    if (!condition) throw new Error(message);
}

function gcd(a,b) {
    while (b) [a,b] = [b,a%b];
    return a;
}

// Read every physical L from its bend, preserving edge multiplicities only
// until the set of restrictions on each chosen residue has been formed.
function geometry(m, a, b) {
    const pairs = Array.from({length:m}, () => new Set());
    let loop = false;
    const value = (x,y) => (a*x+b*y)%m;
    for (let i = 0; i < 15; ++i) for (let j = 0; j < 15; ++j) {
        for (let gap = 1; gap <= i && j+gap < 15; ++gap) {
            const edge = [value(i-gap,j), value(i,j), value(i,j+gap)];
            const vertices = [...new Set(edge)];
            if (vertices.length === 1) {
                loop = true;
                continue;
            }
            for (const v of vertices) {
                const others = vertices.filter(w => w !== v).sort((p,q) => p-q);
                pairs[v].add(others[0]*m + others[others.length-1]);
            }
        }
    }
    const links = pairs.map(link => {
        const packed = [];
        for (const item of link) packed.push(Math.floor(item/m),item%m);
        return Uint8Array.from(packed);
    });
    return {loop, links};
}

while (pos < proof.length) {
    const m = proof[pos++], a = proof[pos++], b = proof[pos++];
    const size = proof.readUInt32BE(pos);
    pos += 4;
    const end = pos+size;
    check(m>=15 && m<=50 && a<m && b<m && size>0 && end<=proof.length, "invalid record header");
    const {loop,links} = geometry(m,a,b);
    const assignment = new Uint8Array(m);
    function walk(used) {
        check(pos<end, "truncated subtree");
        const v = proof[pos++];
        check(v<m && assignment[v]===0, "invalid branch vertex");
        let forbidden = 0;
        const link = links[v];
        for (let i=0; i<link.length; i+=2) {
            const color = assignment[link[i]];
            if (color && color===assignment[link[i+1]]) forbidden |= 1<<color;
        }
        ++nodes;
        for (let c=1; c<=Math.min(3,used+1); ++c) {
            if (forbidden & (1<<c)) continue;
            assignment[v] = c;
            walk(Math.max(c,used));
            assignment[v] = 0;
        }
    }
    if (proof[pos]===255) {
        check(loop && size===1, "missing literal singleton");
        ++loops;
        ++pos;
    } else {
        walk(0);
    }
    check(end===pos, "unconsumed subtree");
    const name = [m,a,b].join("/");
    check(!representatives.has(name), "duplicate header");
    representatives.add(name);
    ++records;
}

// Start from every physical coefficient pair rather than using the generator's
// enumeration. A reduced modulus below 15 has the literal positive step m.
let triples = 0, trivial = 0;
for (let m=1; m<=50; ++m) for (let a=0; a<m; ++a) for (let b=0; b<m; ++b) {
    ++triples;
    const g = gcd(m,gcd(a,b));
    const q = m/g;
    if (q<15) {
        ++trivial;
        continue;
    }
    let found = false;
    for (let u=1; u<q && !found; ++u) {
        if (gcd(u,q)!==1) continue;
        const x = (a/g*u)%q, y = (b/g*u)%q;
        found = representatives.has([q,x,y].join("/")) || representatives.has([q,y,x].join("/"));
    }
    check(found, "uncovered coefficient pair");
}
console.log(JSON.stringify({side:15,maximumModulus:50,coefficientTriples:triples,
    shortPeriodCases:trivial,proofRecords:records,branchNodes:nodes,singletonRecords:loops,
    uncompressedSha256:crypto.createHash("sha256").update(proof).digest("hex")},null,2));
