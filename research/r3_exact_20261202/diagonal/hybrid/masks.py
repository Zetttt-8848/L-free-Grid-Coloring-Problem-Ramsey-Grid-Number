"""Enumerate all size-k sets hitting the certified rigidity cores."""
from functools import lru_cache
from itertools import combinations
import json,lzma
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load_cores():
    path=HERE.parent/'discovery.json'
    raw=path.read_bytes() if path.exists() else lzma.decompress(path.with_suffix('.json.xz').read_bytes())
    return [sum(1<<(d+20) for d in row['fixed']) for row in json.loads(raw)['cores']]
def enumerate_masks(cores,k,limit):
    survivors=set()
    visited=set()
    ordered=sorted(set(cores),key=lambda x:(x.bit_count(),x))
    def visit(mask,left):
        if mask in visited:return
        visited.add(mask)
        conflict=next((q for q in ordered if not q&mask),0)
        if conflict:
            if left:
                while conflict:
                    bit=conflict&-conflict;conflict-=bit
                    visit(mask|bit,left-1)
        else:
            free=[i for i in range(41) if not mask>>i&1]
            for choice in combinations(free,left):
                survivors.add(mask|sum(1<<v for v in choice))
                if len(survivors)>limit:raise ValueError('survivor cap exceeded')
    visit(0,k)
    return [tuple(i-20 for i in range(41) if m>>i&1) for m in sorted(survivors)],len(visited)
if __name__=='__main__':
    c=load_cores(); masks,visited=enumerate_masks(c,9,50000)
    out={'k':9,'count':len(masks),'nodes':visited,'cores':len(c),'masks':masks}
    (HERE/'masks.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['count'],visited,len(c))
