"""Resume the deterministic quotient search at the first unrecorded mask."""
import argparse,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'first_open'))
from solve import instance,solve,SEED
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--seconds',type=float,default=30)
    parser.add_argument('--per-mask',type=float,default=2)
    parser.add_argument('--count',type=int,default=610)
    args=parser.parse_args();start=time.monotonic()
    dst=HERE/'trials.jsonl'
    seen={tuple(json.loads(line)['release']) for line in dst.read_text().splitlines()} if dst.exists() else set()
    masks=json.loads((HERE/'masks.json').read_bytes())['masks']
    grid=json.loads(SEED.read_bytes())['grid']
    count=0
    with dst.open('a') as f:
        for release in masks:
            if tuple(release) in seen:continue
            cells,clauses=instance(grid,set(release),True)
            trial=solve(max(cells)+1,clauses,min(start+args.seconds,time.monotonic()+args.per_mask))
            row={k:v for k,v in trial.items() if k in ('nodes','status','trace')}
            row['release']=release
            if trial['status']=='SAT':
                col=trial['model']
                row['grid']=[[col[cells[21*x+y]] for y in range(21)] for x in range(21)]
            f.write(json.dumps(row,separators=(',',':'))+'\n');f.flush()
            count+=1
            if trial['status']=='SAT' or count>=args.count or time.monotonic()>=start+args.seconds:break
    print('added',count,'total',count+len(seen),'of',len(masks))
if __name__=='__main__':main()
