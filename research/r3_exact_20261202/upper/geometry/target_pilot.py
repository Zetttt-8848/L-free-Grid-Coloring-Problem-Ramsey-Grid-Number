"""Check the five prespecified support-floor targets against archived proper words first."""
import itertools,json,subprocess,sys
from pathlib import Path
from star import HERE,RESEARCH,problem
def main(binary):
    cells,edges,*_=problem(); targets=json.loads((HERE/'targets_wide.json').read_text())['candidates']
    words=json.loads((RESEARCH/'weak_triangle_20261123/data/order14_extension_minima.json').read_text())
    out=[]
    for row in targets:
        inside=set(row['support']); best=None
        for j,rec in enumerate(words):
            for perm in itertools.permutations(range(3)):
                c={}
                for (x,y),v in zip(cells,rec['witness']):
                    bary=[x-y-1,y,13-x];a,b,d=[bary[k] for k in perm];c[1+a+b,b]=v
                distinct=[len({c[p] for p in e}) for e in edges]
                if 1 in distinct:raise ValueError('improper reference')
                cost=sum(i not in inside and v==3 for i,v in enumerate(distinct))
                if best is None or cost<best[0]:best=(cost,j,perm)
        rec={'size':len(inside),'rhs':row['rhs'],'witness':best}
        if best[0]<row['rhs']:rec['status']='REFUTED'
        else:
            r=subprocess.run([binary,'14',str(row['rhs']-1),'25000000'],input=' '.join(map(str,sorted(inside))),text=True,capture_output=True,check=True,timeout=60)
            result=json.loads(r.stdout)
            rec['run']=result
            rec['status']='REFUTED' if result['leaves'] else ('PROVED' if result['complete'] else 'UNDECIDED')
        out.append(rec)
    (HERE/'target_pilot.json').write_text(json.dumps(out,indent=2)+'\n')
    print([(r['size'],r['rhs'],r['witness'][0],r['status']) for r in out])
if __name__=='__main__':main(sys.argv[1])
