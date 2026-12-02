"""Stdlib-only replay of every joint T14 price from literal triples and integer duals."""
from pathlib import Path
import gzip,json,lzma
from fractions import Fraction
from math import ceil

HERE=Path(__file__).resolve().parent
def need(c):
    if not c:raise ValueError('replay mismatch')

def main():
    data=json.loads(gzip.decompress((HERE/'simultaneous.json.gz').read_bytes()))
    original=json.loads(lzma.decompress((HERE.parents[2]/'r3_side138_20261126/certificate.json.xz').read_bytes()))
    rules=[]
    for r in original['rules']:
        lim=136-r['dilation']*(r['order']-2)
        xy=set()
        for x,y in r['translations_xy']:
            if x+y>lim:
                if y>0:y-=1
                else:x-=1
            if min(x,y)>=0 and x+y<=lim:xy.add((x,y))
        if xy:rules.append((r,2*len(xy)))
    T=[((x,y),(x+d,y),(x+d,y+d)) for x in range(1,14) for y in range(x) for d in range(1,14-x)]
    def trans_mask(n,dx,dy):
        pts={(x+dx,y+dy) for x in range(1,n) for y in range(x)}
        return [int(all(v in pts for v in e)) for e in T]
    bary=[(x-y-1,y,13-z) for (x,y),(z,_),_ in T]
    keys=[(z-x,*sorted(b)) for ((x,_),(z,_),_),b in zip(T,bary)]
    ids={key:i for i,key in enumerate(sorted(set(keys)))}
    faces=[b.count(0) for b in bary]
    B=[[2+int(f==1) for f in faces],[3-max(0,f-1) for f in faces]]
    rhs=[30,42]
    for n,scale,boost,floor in [(13,1,2,41),(12,1,1,25),(11,1,1,22),(11,2,3,49)]:
        group=[]
        for u in range(15-n):
            for v in range(15-n-u):
                group.append([scale+boost*c for c in trans_mask(n,u+v,v)])
        B.extend(group);rhs.extend([floor]*len(group));B.append(list(map(sum,zip(*group))));rhs.append(len(group)*floor)
    targets=[]
    for n in [11,12,13]:
        for x in range(15-n):
            for y in range(x+1):
                B.append(trans_mask(n,x,y));targets.append(n)
    # Derived floors for order 11,12,13 at host count 15,16,17,18,19,>=20.
    cutoff={15:[7,10,13],16:[7,10,13],17:[5,8,12],18:[5,7,12],19:[4,6,11],20:[3,6,11]}
    oldsum=gain=0;seen=set()
    for idx,m,base,best,cases,declared in data['records']:
        r,m0=rules[idx];need(r['order']==14 and m0==m and idx not in seen);seen.add(idx)
        w=r['weights']
        if r['sym']:w=[w[ids[k]] for k in keys]
        old=max(sum(sorted(w)[:15]),max(ceil(c*min(Fraction(v,z) for v,z in zip(w,row))) for c,row in zip(rhs,B)))
        need(old==base)
        vals=[]
        for t,terms in zip(range(15,21),cases,strict=True):
            bs=rhs+[cutoff[t][n-11] for n in targets]
            remaining=[x*data['denominator'] for x in w]
            credit=0
            for j,mul in terms:
                need(isinstance(j,int) and 0<=j<len(B) and isinstance(mul,int) and mul>=0)
                credit+=bs[j]*mul
                for c,z in enumerate(B[j]):remaining[c]-=z*mul
            remaining.sort()
            if t==20:credit+=sum(min(z,0) for z in remaining[t:])
            vals.append(ceil(Fraction(credit+sum(remaining[:t]),data['denominator'])))
        need(vals==declared and max(old,min(vals))==best)
        oldsum+=m*old;gain+=m*(best-old)
    need(seen=={i for i,(r,m) in enumerate(rules) if r['order']==14})
    expected=sum(a for m,d,a in json.loads((HERE.parent/'consumer/transfer137.json').read_text())['unconditional_scores_by_order_dilation'] if m==14)
    need(oldsum==expected==data['old'] and gain==data['gain'])
    print(f'PASS: 480 order-14 weights, 2880 case prices, original contribution {oldsum}, exact gain {gain}.')
if __name__=='__main__':main()
