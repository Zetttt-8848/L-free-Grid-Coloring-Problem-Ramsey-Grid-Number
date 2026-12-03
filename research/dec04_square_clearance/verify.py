"""Replay the 15 small unit-propagation refutations and the side-15 boundary control."""
from collections import defaultdict, deque
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
def cnf(word):
    n=16
    var=lambda x,y,c:1+3*(n*x+y)+c
    clauses=[]
    for x in range(n):
        for y in range(n):
            a=[var(x,y,c) for c in range(3)]
            clauses.append(a)
            clauses.extend([[-a[i],-a[j]] for i in range(3) for j in range(i)])
    for d in range(1,n):
        for x in range(n-d):
            for y in range(n-d):
                clauses.extend([[-var(x,y,c),-var(x+d,y,c),-var(x+d,y+d,c)] for c in range(3)])
    for i in range(8):
        for j in range(8):
            clauses.append([var(5+i,3+j,int(word[8*i+j]))])
    return clauses

class Formula:
    def __init__(self, clauses):
        self.rows=[]
        self.incident=defaultdict(list)
        self.units=[]
        for row in clauses:self.add(row)

    def add(self, row):
        number=len(self.rows)
        for lit in row:self.incident[lit].append(number)
        self.rows.append(tuple(row))
        if len(row)==1:self.units.append(row[0])

    def rup(self, row):
        trail=deque(self.units)
        trail.extend(-x for x in row)
        truth=set()
        while trail:
            a=trail.popleft()
            if -a in truth:return True
            if a in truth:continue
            truth.add(a)
            for i in self.incident[-a]:
                c=self.rows[i]
                if any(x in truth for x in c):continue
                free=[x for x in c if -x not in truth]
                if not free:return True
                if len(free)==1:trail.append(free[0])
        return False

def run():
    coredata=json.loads((HERE/'core_proofs.json').read_bytes())
    assert len(coredata)==15
    recorded={line.split()[0] for line in (HERE/'reduction.txt').read_text().splitlines()[1:]}
    assert recorded==set(coredata)
    steps=0
    for word,proof in coredata.items():
        assert len(word)==64 and set(word)==set('012')
        f=Formula(cnf(word))
        assert proof and not proof[-1]
        for i,row in enumerate(proof):
            assert (row or i==len(proof)-1) and all(1<=abs(x)<=768 for x in row)
            assert f.rup(row),(word,i)
            f.add(row)
        steps+=len(proof)
    def colors(grid):
        m=len(grid)
        return [len({grid[x][y],grid[x+h][y],grid[x+h][y+h]}) for h in range(1,m) for x in range(m-h) for y in range(m-h)]
    grid=(HERE/'side15.txt').read_text().splitlines()
    assert len(grid)==15 and all(len(row)==15 and set(row)<=set('012') for row in grid)
    assert min(colors(grid))>=2
    assert colors([r[3:12] for r in grid[3:12]]).count(3)==2
    print("Refuted",len(coredata),"canonical cores by",steps,"RUP additions.")
    print("Proper 15-square, exactly two rainbows on its central 9-square.")
if __name__=='__main__':
    run()
