"""Classify sixteen rigid fibers by bit sets of possible third color classes."""
from functools import cache



def residue(cell):
    x,y=divmod(cell,21)
    return (x+3*y)%26


triples=[]
for right in range(21):
    for y in range(21):
        for step in range(1,min(right,20-y)+1):
            bend=21*right+y
            triples.append((bend-21*step,bend,bend+step))
if len(triples)!=2870:
    raise ValueError("physical edge count")
# A pair of fixed residue labels bans its color on every third physical vertex.
pair_cells=[[0]*26 for _ in range(26)]
for edge in triples:
    for t,v in enumerate(edge):
        a,b=residue(edge[(t+1)%3]),residue(edge[(t+2)%3])
        pair_cells[a][b] |= 1<<v
        pair_cells[b][a] |= 1<<v
cell_masks=[sum(1<<cell for cell in range(441) if residue(cell)==r) for r in range(26)]

def bits(z):
    while z:
        bit=z&-z
        yield bit.bit_length()-1
        z-=bit

@cache
def banned(mask):
    result=0
    for a in bits(mask):
        for b in bits(mask):
            result |= pair_cells[a][b]
    return result

# Generate independent residue masks by ordered insertion. If a new color
# class creates a monochromatic edge, it occurs where a banned cell also
# belongs to the proposed class. Old classes closed under taking subsets.
layers=[[0]]
for _ in range(7):
    new=[]
    for before in layers[-1]:
        for v in range(before.bit_length(),26):
            added=before|(1<<v)
            occupied=sum(cell_masks[i] for i in bits(added))
            if not banned(added)&occupied:
                new.append(added)
    layers.append(sorted(new))
if layers[7] or len(layers[6])!=1094:
    raise ValueError("incorrect independence ceiling")


def impossible(masks):
    domains=[7]*441
    for color,mask in enumerate(masks):
        for u in range(441):
            if (mask>>residue(u))&1:
                domains[u]=1<<color
    changed=True
    while changed:
        changed=False
        for edge in triples:
            for i,v in enumerate(edge):
                p,q=[domains[edge[t]] for t in range(3) if t!=i]
                if p==q and p in (1,2,4) and domains[v]&p:
                    domains[v] ^= p
                    if not domains[v]:return True
                    changed=True
    return False


def classify(a,b,c):
    # Encode all possible third masks as bit positions. A precomputed index
    # covers those using each residue, and those forbidding each physical cell.
    choices=layers[c]
    live=(1<<len(choices))-1
    uses=[0]*26
    forbids=[0]*441
    for index,m in enumerate(choices):
        bit=1<<index
        for r in bits(m):uses[r]|=bit
        for v in bits(banned(m)):forbids[v]|=bit
    def compatible(m):
        ok=live
        for v in bits(m):ok &= ~uses[v]
        return ok
    larger={m:compatible(m) for m in layers[a]}
    smaller={m:compatible(m) for m in layers[b]}
    if b==c:
        for index,m in enumerate(choices):
            smaller[m] &= ~((1<<(index+1))-1)
    count=survivors=0
    for A in layers[a]:
        allowed=larger[A]
        bad=banned(A)
        for B in layers[b]:
            if A&B or (a==b and A>=B):continue
            options=allowed & smaller[B]
            count+=options.bit_count()
            common=bad&banned(B)
            while common and options:
                bit=common&-common
                options &= ~forbids[bit.bit_length()-1]
                common-=bit
            for index in bits(options):
                if not impossible((A,B,choices[index])):
                    raise ValueError("unresolved physical template")
                survivors+=1
    print((a,b,c),count,survivors, flush=True)
    return count,survivors


if __name__=="__main__":
    print("independent layers", [len(q) for q in layers], flush=True)
    if classify(6,6,4)!=(41288117,84) or classify(6,5,5)!=(229514757,0):
        raise ValueError("unexpected census")
