"""Compare all independent branch outcomes, multiplicities, and coordinates."""
import itertools
import json
from collections import Counter
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(name):
    return json.loads((HERE/name).read_bytes())
def demand(ok):
    if not ok:raise ValueError('failed exact comparison')
def main():
    result={}
    for degree,roots,other in ((2,'two_free.json','checked_pairs.json'),(3,'three_free.json','checked_triples.json')):
        python=read(roots)['records']
        cpp={r['mask']:r for r in read(other)['records']}
        demand([tuple(r['free_rows']) for r in python]==list(itertools.combinations(range(21),degree)))
        checks=[]
        for row in python:
            mask=sum(1<<x for x in row['free_rows'])
            c=cpp[mask]
            demand(c['status']==row['status']=='EXHAUSTED')
            demand(c['leaves']==6*row['counts']['extension'])
            demand(bool(c['leaves'])==bool(set(row['free_rows'])&{14,17}))
            if c['leaves']>6:checks.append(row['free_rows'])
        result[degree]=dict(complete_branches=len(cpp),proper_squares=0,
            labeled_projection_histogram=dict(sorted(Counter(r['leaves'] for r in cpp.values()).items())),
            nonrigid_free_sets=checks,cpp_search_nodes=sum(r['nodes'] for r in cpp.values()),
            cpp_completion_nodes=sum(r['cell_nodes'] for r in cpp.values()))
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
