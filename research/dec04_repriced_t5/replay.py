"""Run the independent literal enumerator with the new expected gain."""
import hashlib
from pathlib import Path
import sys

def main(weights,selected):
    path=Path(__file__).resolve().parents[1]/'dec04_ten_cells/replay.py'
    data=path.read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(data).hexdigest()=='6c712992c6fb684977fa93482e41183c11f672b330ce507a259c0beb7851b110'
    code=data.decode()
    assert code.count('assert gain==43268878769')==1
    code=code.replace('assert gain==43268878769','assert gain==27551732795')
    env={'__name__':'literal_replay','__file__':str(path)}
    exec(compile(code,str(path),'exec'),env)
    env['main'](weights,selected)

if __name__=='__main__':main(sys.argv[1],sys.argv[2])
