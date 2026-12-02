"""Verify size-k mask coverage independently and replay saved physical proof trees."""
import argparse
from hashlib import sha256
from itertools import combinations
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from independent import read_seed,require
sys.path.insert(0,str(HERE.parent/'first_open'))
from replay import check_model,layout

def all_masks(cores,k):
    # Minimal rigid cores suffice. Every hitting set of size k contains a
    # chosen point of the first unhit core. Memoization eliminates duplicate states.
    cores=sorted({frozenset(s) for s in cores},key=lambda s:(len(s),tuple(sorted(s))))
    small=[]
    for c in cores:
        if all(not t<=c for t in small): small.append(c)
    seen=set();answers=set();universe=set(range(-20,21))
    def visit(selected):
        if selected in seen:return
        seen.add(selected)
        missing=next((c for c in small if not selected&c),None)
        if missing is None:
            for extra in combinations(sorted(universe-selected),k-len(selected)):
                answers.add(selected.union(extra))
        elif len(selected)<k:
            for i in sorted(missing):visit(selected.union([i]))
    visit(frozenset())
    return answers,len(seen)

def program(tree):
    if tree==-1: yield -1; return
    require(isinstance(tree,list) and tree, "malformed trace")
    yield tree[0]; yield len(tree)-1
    for bit,sub in tree[1:]:
        yield bit
        yield from program(sub)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--trials',type=Path,default=HERE/'trials.jsonl')
    p.add_argument('--inventory-only',action='store_true')
    p.add_argument('--masks',type=Path,default=HERE/'masks.json')
    a=p.parse_args()
    raw=HERE.parent/'discovery.json';data=raw.read_bytes() if raw.exists() else lzma.decompress((raw.parent/'discovery.json.xz').read_bytes())
    receipt=json.loads((HERE.parent/'independent_results.json').read_bytes())
    digests={sha256(data).hexdigest()}
    compressed=raw.parent/'discovery.json.xz'
    if compressed.exists():
        payload=compressed.read_bytes()
        require(lzma.decompress(payload)==data,"compressed and plain core bytes disagree")
        digests.add(sha256(payload).hexdigest())
    require(receipt['status']=='PASS' and receipt['certificate_sha256'] in digests,
            'require matching core replay receipt')
    # Core logic is independently certified by independent.py. Pin these exact
    # cores with an uncompressed digest in the batch output.
    cores=json.loads(data)['cores']
    table=json.loads(a.masks.read_bytes())
    survivors,nodes=all_masks([c['fixed'] for c in cores],table['k'])
    listed={frozenset(s) for s in table['masks']}
    require(survivors==listed and len(listed)==len(table['masks'])==table['count'],'inventory differs')
    out={'k':table['k'],'core_input_uncompressed_sha256':sha256(data).hexdigest(),'core_count':len(cores),
         'eligible':len(listed),'mask_search_nodes':nodes}
    if a.inventory_only: print(json.dumps(out,indent=2));return
    t=a.trials
    if not t.exists() and t.with_suffix(t.suffix+'.xz').exists():t=t.with_suffix(t.suffix+'.xz')
    records=lzma.open(t,'rt') if t.suffix=='.xz' else t.open()
    seen=set();full_sat=0;unknown=0;claims=[]
    with tempfile.TemporaryDirectory() as tmp,records:
        cpp=Path(tmp)/'replay'
        subprocess.run(['c++','-std=c++17','-O2',str(HERE/'check_trace.cpp'),'-o',str(cpp)],check=True)
        with tempfile.TemporaryFile(mode='w+t') as stream:
            print(*(c for row in read_seed() for c in row),file=stream)
            for record in records:
                r=json.loads(record);mask=frozenset(r['release'])
                require(mask in listed and mask not in seen and len(mask)==len(r['release']),"bad or duplicate mask")
                seen.add(mask)
                if r['status']=='SAT':
                    groups,index,triples=layout(mask)
                    check_model(r['grid'],groups,index,triples,True)
                    full_sat+=1
                elif r['status']=='UNSAT':
                    claims.append(r['nodes'])
                    print(len(mask),*sorted(mask),r['nodes'],*program(r['trace']),file=stream)
                else:
                    require(r['status']=='UNDECIDED',"unknown solver status")
                    unknown+=1
            stream.seek(0)
            cp=subprocess.run([str(cpp)],stdin=stream,capture_output=True,text=True,check=True)
        require(list(map(int,cp.stdout.split()))==claims,'replay count disagreement')
    out.update(replayed_unsat=len(claims),sat_full=full_sat,undecided=unknown,untested=len(listed-seen),
               replay_nodes=sum(claims),all_k_masks_excluded=len(claims)==len(listed),physical_instance_sha256=sha256(t.read_bytes()).hexdigest())
    print(json.dumps(out,indent=2))
if __name__=='__main__':main()
