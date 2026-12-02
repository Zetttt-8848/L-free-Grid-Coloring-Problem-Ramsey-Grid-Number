"""Detect the nonzero residues of a three-dimensional binary subspace in a target support."""
import json
from itertools import combinations
from collections import defaultdict,Counter
from star import HERE,RESEARCH,problem,stars

def quotient(chosen,vec):
    base={}
    for i in sorted(chosen):
        x=vec[i]
        for k,b in sorted(base.items(),reverse=True):
            if x&(1<<k):x^=b
        if x:base[x.bit_length()-1]=x
    basis=sorted(base.items(),reverse=True)
    def reduce(x):
        for k,b in basis:
            if x&(1<<k):x^=b
        return x
    return reduce

def test(chosen,vec,n):
    reduce=quotient(chosen,vec)
    allrows={f'c{i}':1<<i for i in range(n)}|{f'L{i}':q for i,q in enumerate(vec) if i not in chosen}
    origin={reduce(v):k for k,v in allrows.items()}
    if 0 in origin:raise ValueError('input fails precondition')
    vals=set(origin);pairs=[]
    for x,y in combinations(sorted(vals),2):
        z=x^y
        if y<z and z in vals:pairs.append((x,y,z))
    # A four-point coset of <x,y> can be found as two pairs of
    # residues both differing by x, themselves displaced by y.
    for x,y,xy in pairs:
        for z in vals:
            if z not in (x,y,xy) and z^x in vals and z^y in vals and z^xy in vals:
                rows=[origin[t] for t in (x,y,xy,z,x^z,y^z,xy^z)]
                p=[reduce(allrows[s]) for s in rows]
                if len(set(p))!=7 or p[0]^p[1]!=p[2] or any(p[j+4]!=p[j]^p[3] for j in range(3)):
                    raise ValueError('incorrect witness')
                return rows,len(pairs)
    return [],len(pairs)

def main():
    cells,E,M,F,seed=problem()
    cx={p:i for i,p in enumerate(cells)}
    vec=[sum(1<<cx[p] for p in e) for e in E]
    support=json.loads((HERE/'shells.json').read_text())['radius_two_first_survivor']
    from star import eligible
    tpl=[sum(1<<i for i in t) for t in stars(E)]
    small=[sum(1<<i for i,((x,y),(z,_),_) in enumerate(E) if x-y-1>=a and y>=b and 13-z>=4-a-b)
        for a in range(5) for b in range(5-a)]
    cat=lambda e:tuple(j for j,k in enumerate((e[0][0]-e[0][1]-1,e[0][1],13-e[1][0])) if not k)
    cls=[cat(e) for e in E]
    bins=defaultdict(list)
    for i,j in combinations([i for i in range(364) if i not in seed and len(cls[i])<=1],2):bins[tuple(sorted((cls[i],cls[j])))].append((i,j))
    b0=sum(1<<i for i in seed)
    jobs=[]
    for p,q in combinations(sorted(seed),2):
        b=b0^(1<<p)^(1<<q)
        for i,j in bins[tuple(sorted((cls[p],cls[q])))]:
            b2=b|(1<<i)|(1<<j)
            if eligible(b2,M,F) and all(b2&u for u in small) and all((b2&u).bit_count()!=3 for u in tpl):
                jobs.append((p,q,i,j))
                if len(jobs)==128:break
        if len(jobs)==128:break
    words=json.loads((RESEARCH/'boundary_certificates_20261115/triangle_literal_examples.json').read_text())['14']
    col=dict(zip(cells,''.join(words)))
    w0={i for i,e in enumerate(E) if len({col[p] for p in e})==3}
    if test(w0,vec,len(cells))[0]:raise ValueError('W0 Fano false positive')
    answers=[]
    for p,q,i,j in jobs:
        points,count=test((seed-{p,q})|{i,j},vec,len(cells))
        answers.append([p,q,i,j,points,count])
    r={'prespecified':len(jobs),'exclusions':sum(bool(a[4]) for a in answers),'data':answers,'W0_pass':True}
    (HERE/'fano.json').write_text(json.dumps(r,separators=(',',':'))+'\n')
    print(r['prespecified'],r['exclusions'])
if __name__=='__main__':main()
