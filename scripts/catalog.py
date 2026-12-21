"""Index block shapes only. Do not export literal values or artwork."""
import argparse,json
from pathlib import Path
from native import read,require
def collect(files):
    seen={}
    for f in files:
        j,data=read(f)
        require('targets' in j and 'pageIndex' not in j and 'config.json' not in data and not j.get('meta',{}).get('refactorVersion'),'not a standard Scratch project: '+f.name)
        for t in j['targets']:
            for b in t['blocks'].values():
                if isinstance(b,list):continue
                shape=dict(inputs=sorted(b['inputs']),fields=sorted(b['fields']),shadow=b['shadow'],mutation=sorted(b.get('mutation',{})))
                rows=seen.setdefault(b['opcode'],[])
                if shape not in rows:rows.append(shape)
    return seen
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('files',nargs='+',type=Path)
    a.add_argument('--query',default='')
    o=a.parse_args()
    print(json.dumps({n:r for n,r in collect(o.files).items() if o.query in n},indent=2))
