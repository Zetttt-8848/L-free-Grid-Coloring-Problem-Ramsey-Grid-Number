"""Independently check the new calculation, using the inherited span and outer lemmas."""
import argparse
from bisect import bisect_right
from fractions import Fraction as Q
from functools import cache
import hashlib
import json
import lzma
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF, WIDTH = 21975000, 35990

def check(ok, why):
    if not ok:
        raise ValueError(why)

def main(root):
    raw = (root/"certificate.json.xz").read_bytes()
    check(hashlib.sha256(raw).hexdigest() ==
          "dedb95898bbe726843a68eb733fe8f0bc82c5399f3ea20085afdbd8f487c7c70", "input")
    old = json.loads(lzma.decompress(raw).split(b',"outer_tiers_2seg":',1)[0]+b"}")
    cert = json.loads((HERE/"certificate.json").read_bytes())
    def matrix(name):
        return [[Q(v) for v in line.split(",")] for line in
                (root/"window_tables"/(name+".txt")).read_text().splitlines()]
    weights, targets, probs = matrix("G"), matrix("H"), matrix("p")[0]
    spans = old["b_spans"]
    @cache
    def elementary(n,binary):
        ans = n if binary else (1+isqrt(8*n-7))//2
        multiplicity = 2*elementary(n,False) if binary else 1
        for w in (4,8,12,18,24,35,50,70,100,140,200,280,400,600,850,1200,1800):
            length = n+w-1
            ans = min(ans,(length+isqrt(length**2+4*w*length*multiplicity*(w-1)))//(2*w))
        return ans
    @cache
    def interval_capacity(n):
        if n<=0:
            return 0
        check(n<=spans[-1],"span domain")
        return min(elementary(n,True),bisect_right(spans,n-1)-1)
    alpha = Q(old["window_table_excess"])
    for B,claimed in cert["bands"]:
        # Certify using the weaker test scalar at discrepancy zero.
        upper = (21950000+B*alpha)/(456588*B)
        squared = Q(0)
        template = old["binary_bands"][37]
        for row in template["samples"]:
            i,reverse=row["row"],row["reverse"]
            g = weights[i][::-1] if reverse else weights[i]
            h = targets[i][::-1] if reverse else targets[i]
            for item in row["bins"]:
                j=item["bin"]
                duals=item["duals"]
                for dual in duals:
                    for r in range(j+1):
                        coverage=sum(m for a,b,m in dual if a<=r<=b)
                        check(coverage>=g[r]*1048576,"coefficient coverage")
                prev=0
                for l,r,z in item["blocks"]:
                    first=(l-1)*B//template["B0"]+1
                    last=r*B//template["B0"]
                    if last < first:
                        continue
                    check(prev<first<=last<=B,"disjoint subintervals")
                    prev=last
                    cost=0
                    for a,b,m in duals[z]:
                        check(0<=a<=b<=j and m>0,"arc")
                        size=(b-a+1)*B if b<j else (j-a)*B+last-int(reverse)
                        cost+=m*interval_capacity(size)
                    lower=max(Q(0), h[j]-upper*cost/20971520)
                    squared+=probs[i]*(last-first+1)*lower**2
        check(squared>=Q(claimed),"discrepancy")
    print("Seven endpoint variance estimates passed with the weaker zero-discrepancy scalar.")
    r=list(map(int,old["window_correlations"]))+[0]
    den=int(old["window_denominator"])
    inner=old["inner_thresholds"]
    @cache
    def integrated(B):
        # Prefix sums over whole width-B coarse bins, including lag zero.
        out=[0]
        for j in range(200):
            out.append(out[-1]+B*B*r[j]+B*(B-1)//2*(r[j+1]-r[j]))
        return out
    rows=cert["rows"]
    for offset,c,B,i in rows:
        p,k=REF-offset,c+1
        bw,ds=cert["bands"][i]
        check(bw==B and 400*B<p<=21950000 and k>=456588,"band domain")
        check(inner[0]<=p-200*B and p<inner[-1],"Golomb threshold domain")
        def mass(last):
            if last<=0:
                return 0
            size=min(last+1,B*200)
            j,t=divmod(size,B)
            val=integrated(B)[j]
            if t:
                val+=t*B*r[j]+t*(t-1)//2*(r[j+1]-r[j])
            return val-B*r[0]
        base=mass(200*B-1)
        energy=k*B*r[0]+4*4599*base
        for length in inner:
            energy+=2*(mass(p-length)+mass(p-length-1))
        check(k*k*den*B*B>(p+B*alpha-Q(ds))*energy,"row inequality")
    print("All 570 rows passed by summing the contributions of individual Golomb thresholds.")
    v=[i*(WIDTH+1-i)*(5*(WIDTH+1)**2+6*i*(WIDTH+1-i)) for i in range(1,WIDTH+1)]
    initial=[sum(a*b for a,b in zip(v,v[d:])) for d in range(10)]
    # Product of two quartics summed to WIDTH-d is a polynomial of degree <=9.
    diffs=[]
    while initial:
        diffs.append(initial[0])
        initial=[b-a for a,b in zip(initial,initial[1:])]
    corr=[]
    for _ in range(WIDTH):
        corr.append(diffs[0])
        for j in range(9):
            diffs[j]+=diffs[j+1]
    check(all(a>b>0 for a,b in zip(corr,corr[1:])) and corr[-1]==v[0]*v[-1],"weights")
    cuts=[x[0] for x in rows]
    check(all(x<y for x,y in zip(cuts,cuts[1:])) and
          all(a[1]-1==b[1] for a,b in zip(rows,rows[1:])),"step table")
    for n,expected in ((21947731,936525691682134438484918646616529826730468944),
                       (21947730,-46893032033700989088655322591050555285020240)):
        offset=REF-n
        check(cuts[0]<=offset+1 and cuts[-1]>=offset+WIDTH+10,"profile length")
        margin=-3*n*corr[0]
        for d in range(1,WIDTH):
            vcap=sum(rows[bisect_right(cuts,offset+d+j)-1][1] for j in range(12))
            margin+=2*(n-d-4*vcap)*corr[d]
        last=0
        for j in range(1,len(rows)-1):
            c=cuts[j]-offset
            if c>WIDTH or cuts[j+1]-cuts[j]<12:
                continue
            for size,loss in ((39,99),(32,80),(28,77),(26,75),(20,41)):
                lo=c-size
                if lo>=max(1,cuts[j-1]-offset,last+1):
                    margin+=8*loss*corr[c-1]
                    last=c-1
                    break
        check(margin==expected,"outer margin")
        print(n,margin)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--upstream",type=Path,default=HERE.parent/"r4_mcf_minimax_20261126")
    main(ap.parse_args().upstream)
