from bench import *
from collections import Counter
import numpy as np, pyvista as pv, csv
from sim2web.config import load_config,config_from_dict
from sim2web.pipeline import build
from sim2web.vtkxml import component_names
from sim2web.regions import identify_void
sys.path.insert(0,str(OUT.parent/"r14/T1_contacts"))
import measure as t
def contacts(mode):
    t.TEMP=TEMP/mode
    t.out=OUT/mode
    t.out.mkdir(exist_ok=True)
    def configure(data,base_dir):
        data['geometry']['contact_coverage']=mode
        return config_from_dict(data,base_dir=base_dir)
    t.config_from_dict=configure
    t.synthetic()
    rows=list(csv.DictReader((t.out/'synthetic.csv').open(encoding='utf-8-sig')))
    assert len(rows)==25 and all(int(r['missing'])==int(r['extra'])==0 for r in rows)
def oneface():
    import collections
    def scan(site):
        s=pv.read(next(site.rglob("excavation_surface.vtp")))
        areas=s.compute_cell_sizes(length=False,volume=False)['Area']
        counter=collections.Counter()
        values={}
        for size,indices,rows in t.keys(s,1e-6):
            for idx,key in zip(indices,map(bytes,rows)):
                counter[key]+=1
                values[key]=dict(area=float(areas[idx]),source=int(s.cell_data['Source_Cell_ID'][idx]),points=s.get_cell(idx).points.tolist())
        return counter,values
    a,av=scan(Path("C:/swv_r4_20261121/model_runs/D/site/model_cache"))
    b,bv=scan(BASE/'D/site/model_cache')
    save(OUT/'caseD.json',dict(old=sum(a.values()),new=sum(b.values()),old_only=[av[k] for k in (a-b).elements()],new_only=[bv[k] for k in (b-a).elements()]))
def inventory():
    arrays={}
    for k,n in NAMES.items():
        cfg=load_config(ROOT/"examples"/n/"sim2web.yaml")
        path=Path(cfg.resolved_stages()[0].file)
        m=pv.read(path)
        arrays[k]=dict(file=path.name,point=list(m.point_data.keys()),cell=list(m.cell_data.keys()),field=list(m.field_data.keys()),components=component_names(path),order=cfg.fields.stress.order)
        if k=='A':
            g=m.cell_data['Group Slot : Default']
            z=identify_void(m,cfg).mask
            arrays[k]['void_total']={str(i):[int(z[g==i].sum()),int((g==i).sum())] for i in np.unique(g)}
        del m
    save(OUT/'inventory.json',arrays)
def grouped():
    target=TEMP/"group"
    target.mkdir(exist_ok=True)
    m=t.block(range(5),range(5),range(4))
    x,y,z=m.cell_centers().points.T
    detached=(x<1)&(y<1)
    loose=m.extract_cells(detached)
    loose.points[:,:2]-=0.2
    m=pv.merge([m.extract_cells(~detached),loose],merge_points=False)
    m.clear_data()
    x,y,z=m.cell_centers().points.T
    exc=(x>1)&(x<3)&(y>1)&(y<3)
    S=np.zeros((len(x),6))
    S[:,:3]=-1
    S[exc|((x<1)&(y<1))]=0
    low=(x>1)&(x<2)&(y<1)
    S[low]=0
    S[low,0]=np.array([1e-6,1e-4,1e-3])[z[low].astype(int)]
    m.cell_data["group"]=np.where(exc,"excavation","rock")
    m.cell_data["S"]=S
    m.save(target/"test.vtu")
    # Four walls with two columns and three storeys. Vertex multiset keys.
    ref=Counter()
    for a in (0,1):
        for v in (1,3):
            for b in (1,2):
                for z0 in range(3):
                    ref[tuple(sorted(tuple(([v,i] if not a else [i,v])+[j]) for i in (b,b+1) for j in (z0,z0+1)))]+=1
    data=[]
    for st in ['labels','stress','labels_then_stress']:
        for th in [1e-8,1e-6,1e-4,1e-2]:
            cfg=config_from_dict(dict(schema="sim2web-config/1",title="Label test",input=dict(stages=[dict(file='test.vtu',name='test')]),
              fields=dict(stress=dict(name='S',order='XX,YY,ZZ,XY,YZ,XZ',unit='MPa',unit_check=False)),
              geometry=dict(primary="excavation",exterior=dict(enabled=False),excavation=dict(enabled=True,strategy=st,null_threshold=th,label_fields=['group'],label_tokens=['excavation'])),sections=dict(enabled=False)),base_dir=target)
            out=build(cfg,copy_viewer=False)
            s=pv.read(cfg.cache_dir/'test/excavation_surface.vtp')
            got=Counter(tuple(sorted(map(tuple,s.get_cell(i).points.tolist()))) for i in range(s.n_cells))
            v=identify_void(m,cfg)
            data.append(dict(strategy=st,threshold=th,faces=s.n_cells,reference=sum(ref.values()),extra=sum((got-ref).values()),missing=sum((ref-got).values()),extra_faces=list((got-ref).elements()),missing_faces=list((ref-got).elements()),false_positives=np.flatnonzero(v.mask&~exc).tolist(),zero_rock=np.flatnonzero((np.abs(S).max(axis=1)==0)&~exc).tolist(),diagnostics=out.stages[0].report['void_diagnostics']))
    save(OUT/'grouped.json',data)
if __name__=='__main__':
    grouped()
    for mode in ('full','sampled'):contacts(mode)
    inventory()
    oneface()
