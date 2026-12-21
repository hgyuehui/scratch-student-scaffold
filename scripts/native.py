"""Native block graph builder and non-destructive editor. Python 3.10+."""
import argparse, hashlib, json, zipfile
from pathlib import Path

def require(ok, message):
    if not ok:
        raise ValueError(message)

def read(path):
    with zipfile.ZipFile(path) as z:
        require(sum(i.file_size for i in z.infolist()) <= 256*1024**2, 'archive too large')
        require(len(z.namelist()) == len(set(z.namelist())), 'duplicate entry')
        data = {n:z.read(n) for n in z.namelist()}
    return json.loads(data.pop('project.json')), data

def active(j):
    return j['page'+str(j['pageIndex'])] if 'pageIndex' in j else j

def check(j, data):
    pages = [v for k,v in j.items() if k.startswith('page') and isinstance(v,dict) and 'targets' in v] or [j]
    active(j)
    for p in pages:
        require(sum(t['isStage'] for t in p['targets'])==1, 'expected one stage')
        for t in p['targets']:
            for a in t.get('costumes',[])+t.get('sounds',[]):
                name=a.get('md5ext') or a['assetId']+'.'+a['dataFormat']
                require(name in data,'missing asset '+name)
            blocks=t['blocks']
            incoming={}
            for key,b in blocks.items():
                if isinstance(b,list):
                    require(b[0] in (12,13),'invalid compact block')
                    continue
                require(b.get('opcode'), 'empty opcode')
                refs=[b.get('next')]
                for v in b['inputs'].values():
                    require(isinstance(v,list) and len(v)>=2 and v[0] in (1,2,3),'invalid input')
                    refs.extend(v[1:])
                for child in refs:
                    if not isinstance(child,str):continue
                    require(child in blocks,'missing block '+child)
                    require(child not in incoming,'shared child '+child)
                    incoming[child]=key
            done=set()
            for key,b in blocks.items():
                if isinstance(b,dict):
                    require(b.get('parent')==incoming.get(key) and b['topLevel']==(key not in incoming),'bad parent '+key)
                path=set()
                while key in incoming and key not in done:
                    require(key not in path,'cycle')
                    path.add(key)
                    key=incoming[key]
                done.update(path)
    return sum(len(t['blocks']) for t in active(j)['targets'])

def save(j,data,out):
    n=check(j,data)
    out=Path(out)
    require(not out.exists(),'choose a new output path')
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('project.json',json.dumps(j,ensure_ascii=False,separators=(',',':')))
        for k,v in data.items():z.writestr(k,v)
    check(*read(out))
    print(out,n,'blocks (structural check only)')

def project():
    return dict(targets=[],monitors=[],extensions=[],meta=dict(semver='3.0.0',vm='0.2.0',agent='Student Scaffold'))

def target(p,data,name,svg,cx,cy,x=0,y=0):
    stage=not p['targets']
    raw=svg.encode()
    aid=hashlib.md5(raw).hexdigest()
    data[aid+'.svg']=raw
    costume=dict(name='scene' if stage else name,bitmapResolution=1,dataFormat='svg',assetId=aid,md5ext=aid+'.svg',rotationCenterX=cx,rotationCenterY=cy)
    t=dict(isStage=stage,name=name,variables={},lists={},broadcasts={},blocks={},comments={},currentCostume=0,costumes=[costume],sounds=[],volume=100,layerOrder=len(p['targets']))
    if stage:t.update(tempo=60,videoTransparency=50,videoState='off',textToSpeechLanguage=None)
    else:t.update(visible=True,x=x,y=y,size=100,direction=90,draggable=False,rotationStyle="don't rotate")
    p['targets'].append(t)
    return t

def block(op,inputs=None,fields=None,shadow=False,mutation=None):
    return dict(opcode=op,inputs=inputs or {},fields=fields or {},shadow=shadow,mutation=mutation)

def stack(t,items,x=60,y=60):
    """Nested dictionaries become reporters, lists of dictionaries become substacks."""
    blocks=t['blocks']
    def add(seq,parent):
        first=prev=None
        for spec in seq:
            i=len(blocks)+1
            key='s'+str(t['layerOrder'])+'b'+str(i)
            while key in blocks:
                i+=1
                key='s'+str(t['layerOrder'])+'b'+str(i)
            b=dict(opcode=spec['opcode'],parent=prev or parent,next=None,inputs={},fields=spec.get('fields',{}),shadow=spec.get('shadow',False),topLevel=not(prev or parent))
            if spec.get('mutation') is not None:b['mutation']=spec['mutation']
            blocks[key]=b
            if prev:blocks[prev]['next']=key
            if b['topLevel']:b.update(x=x,y=y)
            for k,v in spec.get('inputs',{}).items():
                if isinstance(v,dict):v=[1 if v.get('shadow') else 2,add([v],key)]
                elif isinstance(v,list) and v and isinstance(v[0],dict):v=[2,add(v,key)]
                elif isinstance(v,str):v=[1,[10,v]]
                elif isinstance(v,(float,int)):v=[1,[4,str(v)]]
                b['inputs'][k]=v
            first=first or key
            prev=key
        return first
    return add(items,None)

def cli():
    parser=argparse.ArgumentParser()
    parser.add_argument('action',choices=['inspect','check','unpack','pack'])
    parser.add_argument('file',type=Path)
    parser.add_argument('output',nargs='?',type=Path)
    a=parser.parse_args()
    if a.action=='pack':
        # Archive entries never become filesystem paths.
        j=json.loads(a.file.read_text(encoding='utf-8-sig'))
        _,data=read(a.file.with_suffix('.source'))
        save(j,data,a.output)
        return
    j,data=read(a.file)
    p=active(j)
    if a.action=='unpack':
        require(a.output.suffix=='.json' and not a.output.exists() and not a.output.with_suffix('.source').exists(),'choose a fresh .json name')
        a.output.with_suffix('.source').write_bytes(a.file.read_bytes())
        a.output.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(dict(page=j.get('pageIndex'),app=json.loads(data.get('config.json',b'{}')).get('appInfo'),extensions=p.get('extensions',[]),targets=[(t['name'],len(t['blocks'])) for t in p['targets']]),ensure_ascii=False))
    if a.action=='check':print(check(j,data),'blocks, structure only')

if __name__=='__main__':cli()
