from bench import *
def diff(a,b,name=''):
    if a==b:return []
    if isinstance(a,dict) and isinstance(b,dict):
        return sum((diff(a.get(k),b.get(k),name+'/'+k) for k in set(a)|set(b)),[])
    if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        return sum((diff(x,y,name+'/'+str(i)) for i,(x,y) in enumerate(zip(a,b))),[])
    return [name]
def audit():
    data={}
    for k,n in NAMES.items():
        record={}
        config=(ROOT/"examples"/n/"sim2web.yaml").read_text(encoding='utf8')
        for filename in ('index.json','build_report.json'):
            values=[]
            for base in (BASE,TEMP):
                site=base/k/'site'
                r=json.loads((site/'model_cache'/filename).read_text(encoding='utf8'))
                expected=hashlib.sha256((config+'\n# override: output.dir='+str(site)).encode()).hexdigest()
                assert r['config_sha256']==expected,(k,filename)
                record[base.name]=dict(path=site,verified_hash=expected)
                values.append(r)
            changes=sorted(diff(*values))
            record[filename]=changes
            other=[x for x in changes if x not in ['/config_sha256','/seconds_total'] and not x.startswith('/stages/0/seconds/')]
            if other:raise RuntimeError([k,other])
        data[k]=record
    save(OUT/'metadata.json',data)
if __name__=='__main__':audit()
