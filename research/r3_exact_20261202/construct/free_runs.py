import argparse,hashlib,json,random,subprocess
from pathlib import Path
from itertools import permutations
from run_independent import SEED,violations
def digest(g):
    return hashlib.sha256(bytes(k for row in g for k in row)).hexdigest()
def orbit(g):
    n=len(g)
    return min(digest([[pi[g[n-1-j][n-1-i] if reflect else g[i][j]] for j in range(n)] for i in range(n)])
               for pi in permutations(range(3)) for reflect in (0,1))
def score(g,seed):
    return {'grid':g,'defects':violations(g),'x_major_uint8_sha256':digest(g),'orbit_sha256':orbit(g),
            'seed_hamming':sum(v!=w for a,b in zip(g,seed) for v,w in zip(a,b))}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('bin');ap.add_argument('--moves',type=int,default=800000);ap.add_argument('--output',type=Path,default=Path('free_results.json'));args=ap.parse_args()
    seed=json.loads(SEED.read_text())['grid'];n=len(seed)
    rect=json.loads((SEED.parents[3]/'boundary_certificates_20261115/rectangle_20_21.json').read_text())
    rect=[[int(i) for i in row] for row in rect]
    rand=random.Random(45247)
    flips=[r.copy() for r in seed]
    for p in rand.sample(range(n*n),64):
        x,y=divmod(p,n);flips[x][y]=(flips[x][y]+rand.randrange(1,3))%3
    starts=[seed[1:]+seed[:1],[r[1:]+r[:1] for r in seed],rect+[[rand.randrange(3) for _ in range(n)]],flips]
    results=[]
    for i,g in enumerate(starts):
        assert len(g)==n and all(len(r)==n for r in g)
        text=str(n)+'\n'+'\n'.join(' '.join(map(str,r)) for r in g)
        lines=subprocess.check_output([args.bin,str(2000+i),str(args.moves)],text=True,input=text).splitlines()
        steps,count=map(int,lines[0].split());flat=list(map(int,lines[1].split()))
        if len(flat)!=441 or set(flat)-set(range(3)):raise ValueError('bad board')
        result=score([flat[t:t+n] for t in range(0,441,n)],seed)
        if len(result['defects'])!=count:raise ValueError('bad internal score')
        results.append({'start_type':['translate-x','translate-y','rectangle-new-row','flip64'][i],'rng_seed':2000+i,'moves':steps,'best':result,'start':score(g,seed)})
        args.output.write_text(json.dumps(results,separators=(',',':'))+'\n')
        print(i,'start',len(results[-1]['start']['defects']),'best',count,'distance',result['seed_hamming'],flush=True)
        if count==0:break
if __name__=='__main__':main()
