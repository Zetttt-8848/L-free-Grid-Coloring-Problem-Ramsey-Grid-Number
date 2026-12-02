"""Exact proper-only repairs, independent geometry, and small reference controls."""
import itertools,json,sys,subprocess,hashlib
from pathlib import Path
from run_independent import SEED,violations

def solve(g,r,cap):
    n=len(g)
    i=str(n)+'\n'+'\n'.join(' '.join(map(str,row)) for row in g)
    raw=subprocess.check_output([sys.argv[1],str(r),str(cap)],text=True,input=i).splitlines()
    s,k=raw[0].split();doc=dict(radius=r,status=s,nodes=int(k))
    if s=='WITNESS':
        board=[list(map(int,x.split())) for x in raw[1:]]
        if len(board)!=n or any(len(row)!=n or not set(row)<=set(range(3)) for row in board):
            raise ValueError('shape or colors')
        if violations(board) or sum(v!=w for a,b in zip(g,board) for v,w in zip(a,b))>r:
            raise ValueError('invalid proper repair')
        doc['grid']=board
    return doc
def main():
    control={}
    for n in [2,3]:
        seed=[[0]*n for _ in range(n)]
        exact=min(sum(v!=0 for v in w) for w in itertools.product(range(3),repeat=n*n)
                  if not violations([w[x*n:(x+1)*n] for x in range(n)]))
        for r in range(exact+1):
            if solve(seed,r,10000)['status']!=('WITNESS' if r==exact else 'EXHAUSTED'):
                raise ValueError('exhaustive control failure')
        control[n]=exact
    seed=json.loads(SEED.read_text())['grid']
    doc={'seed_sha256':hashlib.sha256(SEED.read_bytes()).hexdigest(),'minimum_allzero_edits_controls':control,'levels':[]}
    for r in map(int,sys.argv[2].split(',')):
        row=solve(seed,r,int(sys.argv[3]));doc['levels'].append(row)
        Path(sys.argv[4]).write_text(json.dumps(doc,indent=1)+'\n')
        print(r,row['status'],row['nodes'],flush=True)
        if row['status']!='EXHAUSTED':break
if __name__=='__main__': main()
