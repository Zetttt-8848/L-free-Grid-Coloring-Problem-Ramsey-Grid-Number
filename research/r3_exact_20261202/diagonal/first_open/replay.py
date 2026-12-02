"""Independent branch-tree verifier using direct physical triples and equality blocks."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
SEED=ROOT/'research/coupled_budget_20261108/lower/runs/local71.json'
def require(test,message):
    if not test:raise ValueError(message)

def layout(mask):
    seed=json.loads(SEED.read_bytes())["grid"]
    families={}
    for p in range(441):
        x,y=divmod(p,21)
        ident=p if x-y in mask else (x-y,seed[x][y])
        families.setdefault(ident,[]).append(p)
    groups=sorted(families.values(),key=min)
    index={p:i for i,group in enumerate(groups) for p in group}
    triples=[]
    for q in range(441):
        x,y=divmod(q,21)
        for d in range(1,1+min(x,20-y)):
            triples.append((q-21*d,q,q+d))
    require(len(triples)==2870,"bad square coverage")
    return groups,index,triples

def check_model(g,groups,index,triples,full):
    require(len(g)==21 and all(len(row)==21 for row in g),"shape")
    flat=sum(g,[])
    require(all(type(v)==int and v in (0,1,2) for v in flat),"palette")
    require(all(len({flat[p] for p in block})==1 for block in groups),"seed ties")
    violations=[]
    for triple in triples:
        if len({flat[p] for p in triple})==1:
            require(not full and len({index[p] for p in triple})==3,"model violates constraint")
            violations.append(triple)
    return violations

def prove(groups,index,triples,full,trace):
    rules={tuple(sorted({index[p] for p in tri})) for tri in triples}
    rules=[r for r in rules if full or len(r)<3]
    leaves=nodes=0
    def replay(dom,tree):
        nonlocal leaves,nodes
        nodes+=1
        # Repeated complete passes, scanning all monochrome-color restrictions.
        for _ in range(3*len(dom)+1):
            moved=False; failed=False
            for rule in rules:
                for color in (0,1,2):
                    if any(color not in dom[v] for v in rule):continue
                    others=[v for v in rule if len(dom[v])>1]
                    if not others:
                        failed=True;break
                    if len(others)==1:
                        dom[others[0]].remove(color);moved=True
                if failed:break
            if failed:
                leaves+=1
                require(tree==-1,"expected conflict leaf")
                return
            if not moved:break
        require(isinstance(tree,list) and tree and type(tree[0])==int,"cannot justify conflict")
        v=tree[0]
        require(0<=v<len(dom) and len(dom[v])>=2,"invalid branch variable")
        require(len(tree[1:])==len(dom[v]) and {row[0] for row in tree[1:]}==
                {1<<c for c in dom[v]},"missing branch color")
        for bit,sub in tree[1:]:
            fresh=[s.copy() for s in dom];fresh[v]={bit.bit_length()-1}
            replay(fresh,sub)
    replay([set(range(3)) for _ in groups],trace)
    return nodes,leaves

def main():
    a=argparse.ArgumentParser();a.add_argument('input',nargs='?',type=Path,default=HERE/'results.json')
    path=a.parse_args().input;raw=path.read_bytes()
    require(sha256(SEED.read_bytes()).hexdigest()=='4bfc729a4d2a06a601a2b3f0f8b17153a4564f821219eab2b49aec7d99462557','wrong seed')
    doc=json.loads(raw);groups,index,triples=layout(set(doc['release']))
    report={'input_sha256':sha256(raw).hexdigest(),'release':doc['release']}
    for mode,trial in doc['modes'].items():
        require(mode in ('graph','full'),"unknown mode")
        if trial['status']=='SAT':
            defects=check_model(trial['grid'],groups,index,triples,mode=='full')
            report[mode]={'status':'FINITE-CHECKED MODEL','physical_defects':len(defects),
                          'failing_triples':defects}
        elif trial['status']=='UNSAT':
            n,l=prove(groups,index,triples,mode=='full',trial['trace'])
            require(n==trial['nodes'],"node count mismatch")
            report[mode]={'status':'PROOF REPLAY PASS','nodes':n,'conflict_leaves':l}
        else:report[mode]={'status':'UNDECIDED'}
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
