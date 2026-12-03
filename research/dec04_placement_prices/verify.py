"""Replay the priced S137 transfer and sum every physical and orbit contribution."""
from pathlib import Path
from itertools import combinations
import gzip,hashlib,json,lzma,sys,tempfile
import numpy as np


def main(root):
    here=Path(__file__).resolve().parent
    src=root/'research/r3_exact_20261202/upper/consumer'
    sys.path.insert(0,str(src))
    from transfer import UP,square_transfer
    from caps import literal_upper
    def read(name):
        return json.loads((src/name).read_text())
    raw=(UP/'verify.py').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='8b4c34836e1f2087612fc4ca3eb8412d1629965cb35a5c50737c3e3407c0e59c'
    program=raw.decode()
    def change(old,new):
        nonlocal program
        assert program.count(old)==1
        program=program.replace(old,new)
    prices=json.loads(lzma.decompress((here/'coefficients.json.xz').read_bytes()))
    assert len(prices)==60367 and all(type(t)==int and 0<=t<=256 for t in prices)
    it=iter(prices)
    change('            J_phys += fl1 + fl2','            theta=next(prices)\n            J_phys += theta*(fl1+fl2)')
    change('            J_orbit += 2 * fl1','            J_orbit += 2*theta*fl1')
    change('                    w = wv[ci]','                    w = theta*wv[ci]')
    change('                w = w_phys[ci]','                w = theta*w_phys[ci]')
    change('    cap_phys = 0','    return J_phys,J_orbit,host_I,orbit_sum\n    cap_phys = 0')
    ctx=dict(__file__=str(UP/'verify.py'),__name__='replay',prices=it)
    exec(compile(program,str(UP/'verify.py'),'exec'),ctx)
    cert=square_transfer(ctx['read_json'](UP/'certificate.json.xz'),137)
    with tempfile.TemporaryDirectory() as tmp:
        fp=Path(tmp)/'cert.json'
        fp.write_text(json.dumps(cert))
        J,J2,host,orbit=ctx['verify_certificate'](fp)
    assert next(it,None) is None and J==J2
    n=137
    for h,plane in host.items():
        for x,row in enumerate(plane):
            for y,load in enumerate(row):
                a=x-y;b=y;c=n-1-x-h
                count=1 if b==c else 2
                assert load*count==orbit[h,a,min(b,c),max(b,c)]
    load=np.concatenate([np.array(host[h],dtype=np.int64).ravel() for h in range(1,n)])
    cap=read('caps137.json')
    caps={tuple(v[:3]):16*v[3] for v in cap['prices']}
    cost,res=literal_upper(load,caps,None)
    C=cost-int(res.clip(min=0).sum())
    charges=np.zeros((3,len(load)),dtype=np.int64)
    offsets=[0]+[sum((n-j)**2 for j in range(1,d)) for d in range(1,n)]
    D=0
    with gzip.open(src/'line_cliques.jsonl.gz','rt') as f:
        for line in f:
            axis,k,vs,p=json.loads(line);p*=16
            assert p>0 and len(vs)==len(set(vs)) and all(0<=z<n for z in vs)
            q,r=divmod(len(vs),3)
            D+=p*(3*q*(q-1)//2+r*q)
            for a,b in combinations(sorted(vs),2):
                d=b-a
                x,y=((a,k),(k-d,a),(a,a-k))[axis]
                assert 0<=x<n-d and 0<=y<n-d
                charges[axis,offsets[d]+(n-d)*x+y]+=p
    partition=np.arange(n*n,dtype=np.int32)+n*n
    blocks=json.loads(lzma.decompress((here/'blocks.json.xz').read_bytes()))
    members=[u for row in blocks for u in row]
    assert len(set(members))==len(members) and all(0<=u<n*n for u in members)
    for k,row in enumerate(blocks):
        assert len(row) in (2,3)
        partition[row]=k
    partition=partition.reshape(n,n)
    expected=0
    for d in range(1,n):
        side=n-d
        price=res[offsets[d]:offsets[d]+side**2].reshape((side,side))
        a,b,c=partition[:-d,:-d],partition[d:,:-d],partition[d:,d:]
        for first,second in ((a,b),(a,c),(b,c)):
            expected+=int(price[first==second].sum())
    assert expected==1970348332884
    V=C-D+int(np.maximum(charges.max(axis=0),res).sum())
    assert D==16*281176175841 and C==16*1074011949347
    print(json.dumps(dict(side=n,denominator=16,lower=J,upper=V,margin=J-V,
                          old_margin=read('ten137.json')['final_margin_numerator'],
                          exact_improvement=J-V-read('ten137.json')['final_margin_numerator'],
                          block_count=len(blocks),block_gain_over_48=expected, pair_barrier_over_48=3*(C-J)+expected,positive_multipliers=sum(t>0 for t in prices)),indent=2))

if __name__=='__main__':
    main(Path(sys.argv[1]).resolve())
