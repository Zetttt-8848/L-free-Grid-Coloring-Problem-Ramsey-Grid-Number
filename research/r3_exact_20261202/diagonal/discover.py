"""Find small rigidity certificates and covering trees for local71."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEED = ROOT / 'research/coupled_budget_20261108/lower/runs/local71.json'
grid = json.loads(SEED.read_text())['grid']
n = len(grid)
lines = {i-j for i in range(n) for j in range(n)}
fibers = {}
for x in range(n):
    for y in range(n):
        fibers.setdefault((x-y,grid[x][y]), []).append(x*n+y)
triples = [(x*n+y,(x+d)*n+y,(x+d)*n+y+d) for x in range(n) for y in range(n)
           for d in range(1,n-max(x,y))]
def refute(fixed, record=False):
    """Apply only sound inference rules. Remap inequalities after each merge."""
    steps = []
    parent = list(range(n*n))
    def root(a):
        while parent[a] != a:
            a = parent[a]
        return a
    for (line,_), cells in fibers.items():
        if line in fixed:
            for v in cells[1:]:
                parent[v] = cells[0]
                if record: steps.append(['tie',cells[0],v])
    while True:
        adjacency = {}
        for a,b,c in triples:
            p,q,r = root(a),root(b),root(c)
            if p==q or q==r or r==p:
                if p==q: m,k=p,r
                elif q==r: m,k=q,p
                else: m,k=r,q
                if m==k:
                    if record: steps.append(['edge',a,b,c])
                    return steps if record else True
                if k not in adjacency.get(m,()):
                    adjacency.setdefault(m,set()).add(k)
                    adjacency.setdefault(k,set()).add(m)
                    if record: steps.append(['edge',a,b,c])
        # Batch deductions justified by the pre-merge graph. Test and output
        # conflicts before any later inference would need an inconsistent graph.
        changed = False
        pending=[]
        for u,Nu in adjacency.items():
            for v in sorted(Nu):
                if v<=u:continue
                common=sorted(Nu&adjacency[v])
                if len(common)>1:
                    pending.extend((common[0],b,u,v) for b in common[1:])
        for a,b,u,v in pending:
            a,b,u,v=map(root,(a,b,u,v))
            if a==b:continue
            if len({a,b,u,v})<4:
                if record:steps.append(['clash',u,u] if u==v else ['clash',a,a] if a in (u,v) else ['clash',b,b])
                return steps if record else True
            if record: steps.append(['diamond',a,b,u,v])
            parent[b]=a
            changed=True
        for u,neighbors in adjacency.items():
            for v in neighbors:
                if root(u)==root(v):
                    if record:steps.append(['clash',u,v])
                    return steps if record else True
        if not changed:return None if record else False

def all_cliques(board):
    side=len(board)
    graph={}
    for x in range(side):
        for y in range(side):
            for d in range(1,side-max(x,y)):
                if board[x][y]!=board[x+d][y+d]:continue
                a=(x-y,board[x][y]);b=(x+d-y,board[x+d][y])
                graph.setdefault(a,set()).add(b);graph.setdefault(b,set())
    return sorted((a,b,c,d) for a in graph for b in graph[a]
                  for c in graph[a]&graph[b] for d in graph[a]&graph[b]&graph[c])
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--budget',type=int,default=5)
    parser.add_argument('--seconds',type=int,default=60)
    parser.add_argument('--output',default='discovery.json')
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    start=time.process_time()
    dst=HERE/args.output
    control=json.loads((ROOT/'.agents/skills/directed-l-grid-research/assets/paper20.json').read_text())['rows']
    report={'cliques':all_cliques(grid),'control20_cliques':len(all_cliques(control)),'cores':[],'levels':[]}
    if args.resume:
        report=json.loads(dst.read_text())
        report['levels']=[v for v in report['levels'] if v['status']=='CLOSED']
    cores=[frozenset(row['fixed']) for row in report['cores']]
    def save():
        dst.write_text(json.dumps(report,separators=(',',':'))+'\n')
    def get_core(broken):
        remain=lines-broken
        for i,f in enumerate(cores):
            if not (f&broken):return i
        if time.process_time()-start>args.seconds:raise TimeoutError
        if not refute(remain):return None
        for v in sorted(remain,key=lambda d:(-abs(d),d)):
            if refute(remain-{v}):remain.remove(v)
        steps=refute(remain,True)
        cores.append(frozenset(remain))
        report['cores'].append({'fixed':sorted(remain),'steps':steps})
        return len(cores)-1
    for k in range(len(report['levels']),args.budget+1):
        nodes={};result={'budget':k,'nodes':nodes,'status':'IN_PROGRESS'};report['levels'].append(result)
        def visit(broken):
            key=','.join(map(str,sorted(broken)))
            if key in nodes:return True
            ci=get_core(broken)
            if ci is None:
                result['first_open']=sorted(broken);return False
            nodes[key]=ci
            if len(broken)<k:
                for d in sorted(cores[ci]):
                    if not visit(broken|{d}):return False
            return True
        try:
            closed=visit(frozenset())
            result['status']='CLOSED' if closed else 'INCONCLUSIVE'
        except TimeoutError:
            closed=False;result['status']='BUDGET_LIMIT'
        save()
        print(k,result['status'],len(nodes),len(cores),result.get('first_open'),flush=True)
        if not closed:break
if __name__=='__main__':main()
