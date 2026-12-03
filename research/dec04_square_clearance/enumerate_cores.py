"""Re-run the published equality census with its complete leaves sent to the halo filter."""
import hashlib, subprocess, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
src=HERE.parent/'dec04_nine_square'/'Census.java'
text=src.read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(text).hexdigest()=='b1fffa7141e9ce48e1d17e4f67b89f7a8f70ac05402629cf9e12202ae3db65a9'
s=text.decode()
anchor='supportCounts.merge(a*cells.length+b,1L,Long::sum);'
assert s.count(anchor)==1
s=s.replace(anchor,anchor+' reducer.check(mask);')
s=s.replace('static long nodes;','static long nodes; static Reduce reducer=new Reduce();')
anchor='for(var p:supportCounts.entrySet())'
assert s.count(anchor)==1
s=s.replace(anchor,'System.out.println("surviving colorings "+reducer.alive); reducer.coreCounts.forEach((key,value)->System.out.println(key+" "+value)); '+anchor)
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    (d/'Census.java').write_bytes(s.encode())
    (d/'Reduce.java').write_bytes((HERE/'Reduce.java').read_bytes())
    subprocess.run(['javac','-d',str(d),str(d/'Census.java'),str(d/'Reduce.java')],check=True)
    out=subprocess.check_output(['java','-cp',str(d),'Census'],text=True)
    rows=out.splitlines()
    assert rows[:16]==(HERE/'reduction.txt').read_text().splitlines()
    assert rows[16:]==(src.parent/'independent.txt').read_text().splitlines()
    print('Exhausted the nine-square census, 2,400 propagation survivors and 15 projected cores.')
