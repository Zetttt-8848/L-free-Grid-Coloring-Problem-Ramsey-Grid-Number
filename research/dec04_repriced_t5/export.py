"""Export final PR35 channel scores by replaying its hash-pinned repricer."""
import hashlib
from pathlib import Path
import sys
import numpy as np

def main(initial,root,out):
    program_path=Path(__file__).resolve().parents[1]/'dec04_ten_cells/reprice.py'
    data=program_path.read_bytes().replace(b'\r\n',b'\n')
    digest=hashlib.sha256(data).hexdigest()
    assert digest=='64a25696b7c9066240f56b8f942fce8eef5142eeaf7b3998c650a12a976fb328'
    program=data.decode()
    last="    print('Coupon restart control: margin numerator',value(rebuilt,entries),'over 16')"
    assert program.count(last)==1
    program=program.replace(last,"    return raw,rebuilt,value(rebuilt,entries)")
    env={'__name__':'upstream','__file__':str(program_path)}
    exec(compile(program,str(program_path),'exec'),env)
    residual,charges,margin=env['main'](initial,root)
    assert margin==-1699821800418
    np.savez_compressed(out,res=residual,charges=charges)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
