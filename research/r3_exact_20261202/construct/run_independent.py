"""Independent two-defect branching, with brute-force semantic controls."""
import hashlib,itertools,json,subprocess,sys
from pathlib import Path
DIR=Path(__file__).resolve().parent
SEED=DIR.parents[2]/'research/coupled_budget_20261108/lower/runs/local71.json'
def violations(g):
    n=len(g)
    return [(p,q,r) for y in range(n) for x in range(n) for v in range(x+1,n) if y+v-x<n
            for p,q,r in [((x,y),(v,y),(v,y+v-x))] if g[x][y]==g[v][y]==g[v][y+v-x]]
def call(g,r,budget):
    text=str(len(g))+'\n'+'\n'.join(' '.join(map(str,row)) for row in g)+'\n'
    output=subprocess.check_output([sys.argv[1],str(r),str(budget)],input=text,text=True).splitlines()
    status,nodes=output[0].split()
    record=dict(radius=r,nodes=int(nodes),status=status)
    if status=='WITNESS':
        board=[list(map(int,s.split())) for s in output[1:]]
        h=sum(i!=j for a,b in zip(board,g) for i,j in zip(a,b))
        defects=violations(board)
        if h>r or len(defects)>1 or defects==violations(g):raise ValueError('incorrect witness')
        record.update(grid=board,distance=h,defects=defects)
    return record
def controls():
    # One representative of each one-defect position on S3 and direct edits.
    reps={}
    for word in itertools.product(range(3),repeat=9):
        g=[word[i:i+3] for i in (0,3,6)]
        ds=violations(g)
        if len(ds)==1:reps.setdefault(ds[0],g)
        if len(reps)==5:break
    for e,g in reps.items():
        start=list(itertools.chain.from_iterable(g))
        for r in range(3):
            possible=False
            for k in range(r+1):
                for changed in itertools.combinations(range(9),k):
                    for vals in itertools.product(range(3),repeat=k):
                        a=start.copy()
                        for i,v in zip(changed,vals):a[i]=v
                        ds=violations([a[i:i+3] for i in (0,3,6)])
                        if len(ds)<=1 and e not in ds:possible=True;break
                    if possible:break
                if possible:break
            observed=call(g,r,50000)['status']
            if observed!=('WITNESS' if possible else 'EXHAUSTED'):raise ValueError('S3 regression')
    return len(reps)*3
def main():
    g=json.loads(SEED.read_text())['grid']
    file=Path(sys.argv[4])
    doc={'seed_sha256':hashlib.sha256(SEED.read_bytes()).hexdigest(),'brute_force_controls':controls(),
         'initial_defect':violations(g),'levels':[]}
    for r in map(int,sys.argv[2].split(',')):
        result=call(g,r,int(sys.argv[3]))
        doc['levels'].append(result)
        file.write_text(json.dumps(doc,indent=1)+'\n')
        print(r,result['status'],result['nodes'],flush=True)
        if result['status']!='EXHAUSTED':break
if __name__=='__main__':main()
