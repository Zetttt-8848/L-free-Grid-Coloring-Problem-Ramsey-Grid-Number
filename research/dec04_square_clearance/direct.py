"""Fix each projected core in the full host. Verify UNSAT by literal propagation and branching."""
from pathlib import Path
def solve(word, host=16, ox=5, oy=3):
    m=8
    local={(ox+x,oy+y):int(word[x*m+y]) for x in range(m) for y in range(m)}
    cells=[(x,y) for x in range(host) for y in range(host) if (x,y) not in local]
    idx={p:j for j,p in enumerate(cells)}
    edge=[((x,y),(x+d,y),(x+d,y+d)) for d in range(1,host) for x in range(host-d) for y in range(host-d)]
    domain=[7]*len(cells)
    binary=[];ternary=[]
    for e in edge:
        f=[local[p] for p in e if p in local];v=[idx[p] for p in e if p not in local]
        if len(v)==1 and f[0]==f[1]:domain[v[0]]&=7^(1<<f[0])
        if len(v)==2:binary.append((1<<f[0],*v))
        if len(v)==3:ternary.append(v)
        if len(v)==0:assert len(set(f))>1
    singleton={1,2,4}
    nodes=0
    def visit(a):
        nonlocal nodes
        nodes+=1
        if 0 in a:return False
        while True:
            change=False
            for color,i,j in binary:
                if a[i]==color and a[j]&color:
                    a[j]^=color;change=True
                    if not a[j]:return False
                if a[j]==color and a[i]&color:
                    a[i]^=color;change=True
                    if not a[i]:return False
            for i,j,k in ternary:
                for u,v,w in ((i,j,k),(j,k,i),(k,i,j)):
                    if a[u]==a[v] and a[u] in singleton and a[w]&a[u]:
                        a[w]^=a[u];change=True
                        if not a[w]:return False
            if not change:break
        live=[0]*len(a)
        for color,i,j in binary:
            if a[i]&color and a[j]&color:
                live[i]+=1;live[j]+=1
        for t in ternary:
            for i,j,k in ((t[0],t[1],t[2]),(t[1],t[2],t[0]),(t[2],t[0],t[1])):
                if a[j] in singleton and a[i]&a[j]&a[k]:live[i]+=1
        j=max((i for i,x in enumerate(a) if x not in singleton),key=lambda i:(-a[i].bit_count(),live[i]),default=-1)
        if j<0:return True
        for c in (1,2,4):
            if a[j]&c:
                copy=a[:];copy[j]=c
                if visit(copy):return True
        return False
    return visit(domain),nodes
if __name__=='__main__':
    import json
    for word in sorted(json.loads(Path(__file__).with_name("core_proofs.json").read_text())):
        exists,nodes=solve(word)
        assert not exists
        print(word,nodes)
