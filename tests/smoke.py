from pathlib import Path
import tempfile,sys,copy,xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from native import read,check,save
from catalog import collect
root=Path(__file__).resolve().parents[1]/'examples'
files=list(root.glob('*.sb3'))
assert len(files)==3
assert 'event_whenflagclicked' in collect(files)
with tempfile.TemporaryDirectory() as tmp:
    for f in files:
        p,data=read(f)
        for v in data.values():ET.fromstring(v)
        assert check(p,data)>0
        edited=copy.deepcopy(p)
        edited['targets'][1]['x']=22
        dest=Path(tmp)/f.name
        save(edited,data,dest)
        assert read(dest)==(edited,data) and read(f)==(p,data)
        b=next(iter(edited['targets'][1]['blocks'].values()))
        b['next']='missing'
        try:check(edited,data)
        except ValueError:continue
        raise AssertionError('broken link accepted')
