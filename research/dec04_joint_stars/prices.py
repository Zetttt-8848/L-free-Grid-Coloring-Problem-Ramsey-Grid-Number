"""Rebuild the signed corner and pair prices from the preceding verified checkpoint."""
from pathlib import Path
import sys,hashlib
import numpy as np
def residual(root):
    prev=Path(__file__).resolve().parent.parent/'dec04_placement_prices/verify.py'
    data=prev.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()=='2b22c2dd5e07ecee599ca96b1316a898a4d14666537a0c30ec581bf199796070'
    code=data.decode()
    hook='    print(json.dumps(dict(side=n,denominator=16,lower=J,upper=V,margin=J-V,'
    assert code.count(hook)==1
    code=code.replace(hook,'    return res,charges,J,V\n'+hook)
    env=dict(__file__=str(prev),__name__='prior_verifier')
    exec(compile(code,str(prev),'exec'),env)
    return env['main'](root)
if __name__=='__main__':
    res,charges,J,V=residual(Path(sys.argv[1]).resolve())
    assert J-V==-2128663830693
    np.savez_compressed(sys.argv[2],res=res,charges=charges)
