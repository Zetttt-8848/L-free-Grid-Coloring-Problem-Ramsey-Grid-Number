"""Independent checker orchestration. Run from the repository root or any cwd."""
import argparse
import itertools
import json
import subprocess
import tempfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]

def input_text(rows, k, mode):
    return f'{len(rows)} {k} {mode}\n'+'\n'.join(''.join(map(str,row)) for row in rows)+'\n'

def run(driver,inp,degree,argv=()):
    p=subprocess.run([driver,str(degree),*map(str,argv)],input=inp,text=True,capture_output=True,check=True)
    lines=p.stdout.splitlines()
    data={}
    for ix,line in enumerate(lines):
        if line.startswith('# '):continue
        mask,status,visits,leaves,cnodes=line.split()
        mask=int(mask)
        record=dict(mask=mask,status=status,nodes=int(visits),leaves=int(leaves),cell_nodes=int(cnodes))
        if status=='FOUND':
            n=int(inp.split()[0]);w=[list(map(int,lines[ix+1+r][2:])) for r in range(n)]
            assert all(len(row)==n for row in w)
            assert max(map(max,w))<int(inp.split()[1])
            assert all(not(w[x][y]==w[x+d][y]==w[x+d][y+d]) for d in range(1,n) for x in range(n-d) for y in range(n-d))
            record['witness']=w
        data[mask]=record
    return data

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--degree',type=int,choices=range(5),required=True)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--stop',type=int,default=2147483647)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    paper=json.loads((ROOT/'.agents/skills/directed-l-grid-research/assets/paper20.json').read_text())['rows']
    seed=json.loads((ROOT/'research/coupled_budget_20261108/lower/runs/local71.json').read_text())['grid']
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'check'
        subprocess.run(['c++','-O3','-std=c++17',str(HERE/'independent.cpp'),'-o',str(exe)],check=True)
        controls=[run(exe,input_text(paper,3,'single'),0)[0]['status'],run(exe,input_text([[0]*5 for _ in range(5)],2,'all'),0)[0]['status']]
        if controls!=['FOUND','EXHAUSTED']:raise ValueError(controls)
        data=run(exe,input_text(seed,3,'orbit'),args.degree,(args.start,args.stop))
    masks=sorted(sum(1<<x for x in xs) for xs in itertools.combinations(range(21),args.degree))
    if sorted(data)!=masks[args.start:args.stop]:raise ValueError("incomplete branch coverage")
    result=dict(degree=args.degree,start=args.start,stop=min(len(masks),args.stop),controls=controls,records=list(data.values()))
    args.output.write_text(json.dumps(result,separators=(',',':'))+'\n')
    print(len(data),'cases',sum(d['status']=='FOUND' for d in data.values()),'proper')
if __name__=='__main__':main()
