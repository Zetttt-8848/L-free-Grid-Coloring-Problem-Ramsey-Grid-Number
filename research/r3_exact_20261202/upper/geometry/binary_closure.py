"""Binary row-span closure for three colors mapped to the nonzero vectors of F2^2."""
from collections import Counter,defaultdict
from itertools import combinations
import json
from star import HERE,RESEARCH,problem,stars,ids

def dependence(chosen,vector,inv):
    """Incremental Gaussian elimination with certificates as source-index bits."""
    basis={}
    for i in chosen:
        r,proof=vector[i],1<<i
        while r:
            pivot=r.bit_length()-1
            if pivot not in basis:
                basis[pivot]=(r,proof);break
            v,c=basis[pivot];r^=v;proof^=c
    for pivot in sorted(basis,reverse=True):
        for j in inv[pivot]:
            if j in chosen:continue
            r,pr=vector[j],0
            while r:
                pos=r.bit_length()-1
                if pos not in basis:break
                v,p=basis[pos];r^=v;pr^=p
            if not r:return j,list(ids(pr))
    return None

def main():
    cells,edges,masks,floors,seed=problem()
    cix={c:i for i,c in enumerate(cells)}
    vec=[sum(1<<cix[p] for p in e) for e in edges]
    inv=defaultdict(list)
    for i,q in enumerate(vec):inv[q.bit_length()-1].append(i)
    templates=[sum(1<<i for i in e) for e in stars(edges)]
    t10=[sum(1<<i for i,((x,y),(z,_),_) in enumerate(edges) if x-y-1>=a and y>=b and 13-z>=4-a-b)
        for a in range(5) for b in range(5-a)]
    cat=lambda e:tuple(j for j,k in enumerate((e[0][0]-e[0][1]-1,e[0][1],13-e[1][0])) if not k)
    cls=[cat(e) for e in edges]
    bins=defaultdict(list)
    for u,v in combinations([i for i in range(364) if i not in seed and len(cls[i])<=1],2):
        bins[tuple(sorted((cls[u],cls[v])))].append((u,v))
    seedmask=sum(1<<i for i in seed)
    word=''.join(json.loads((RESEARCH/'boundary_certificates_20261115/triangle_literal_examples.json').read_text())['14'])
    wc={p:w for p,w in zip(cells,word)}
    w0={i for i,e in enumerate(edges) if len({wc[p] for p in e})==3}
    if len(w0)!=17 or dependence(w0,vec,inv):raise ValueError('W0 failed')
    hist=Counter();proofs=[]
    for p,q in combinations(sorted(seed),2):
        start=seedmask^(1<<p)^(1<<q)
        for u,v in bins[tuple(sorted((cls[p],cls[q])))]:
            mask=start|(1<<u)|(1<<v)
            if any(not (mask&m) for m in t10):continue
            if any((mask&m).bit_count()<f for m,f in zip(masks[:16],floors[:16])):continue
            if any((mask&m).bit_count()==3 for m in templates):continue
            chosen=(seed-{p,q})|{u,v}
            proof=dependence(chosen,vec,inv)
            if proof is None:hist['no_dependency']+=1;continue
            j,using=proof;tr=set()
            for i in using:tr.symmetric_difference_update(edges[i])
            if tr!=set(edges[j]) or j in chosen or not set(using)<=chosen:raise ValueError('wrong certificate')
            hist[str(len(using))]+=1
            proofs.append([p,q,u,v,j,using])
    if sum(hist.values())!=22374:raise ValueError('coverage')
    res={'counts':dict(hist),'w0_survives':True,'certificate_format':'drop two, add two, excluded nonselected edge, selected edges whose XOR equals it','certificates':proofs}
    (HERE/'binary_closure.json').write_text(json.dumps(res,separators=(',',':'))+'\n')
    print(dict(hist))
if __name__=='__main__':main()
