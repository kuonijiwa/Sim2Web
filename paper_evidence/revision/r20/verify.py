"""Independent cell-data check, in the original VTP polygon order."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from vtkmodules.vtkIOXML import vtkXMLPolyDataReader
from vtkmodules.util.numpy_support import vtk_to_numpy
from vtkmodules.vtkCommonDataModel import vtkStaticCellLocator,vtkGenericCell
from vtkmodules.vtkCommonCore import vtkPoints,vtkIdList
root=Path(sys.argv[1])
get=lambda f:json.loads(f.read_text(encoding="utf-8"))
index=get(root/'model_cache/index.json')
st=next(s for s in index['stages'] if s['id']=='IV-2')
field='Stress_Min_Principal'
paths={'excavation':next(x['file'] for x in st['layers'] if x['id']=='excavation'),
       'section':next(x['file'] for x in st['sections']['x'] if x['value']==38)}
res=dict(stage=st['id'],field=field,stageRange=st['fields'][field],objects={})
polys={}
for name,rel in paths.items():
    f=root/rel
    reader=vtkXMLPolyDataReader()
    reader.SetFileName(str(f))
    reader.Update()
    poly=reader.GetOutput()
    polys[name]=poly
    cd=poly.GetCellData()
    a=vtk_to_numpy(cd.GetArray(field))
    ids=vtk_to_numpy(cd.GetArray('Source_Cell_ID'))
    assert a.ndim==1 and np.isfinite(a).all() and len(a)==len(ids)==poly.GetNumberOfPolys()
    def record(func):
        i=int(func(a))
        pts=vtk_to_numpy(poly.GetCell(i).GetPoints().GetData()).astype(float)
        same=np.flatnonzero(a==a[i])
        return dict(MPa=float(a[i]),face=i,source=int(ids[i]),xyz=pts.mean(axis=0).tolist(),
                    tiedFaces=same.tolist(),tiedSources=np.unique(ids[same]).tolist())
    res['objects'][name]=dict(file=rel,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),
        count=len(a),min=record(np.argmin),max=record(np.argmax))
old=get(Path('paper_evidence/web_slicing_figures_stages/r11/print_check.json'))['figures']['3']['panels']['window']['camera']
shot=get(Path(sys.argv[2]).with_name('capture.json'))
for key,cmp in [('min',min),('max',max)]:
    hit=cmp([dict(obj=obj,**x[key]) for obj,x in res['objects'].items()],key=lambda m:m['MPa'])
    res[key]=hit
    center=np.array(hit['xyz'])
    card=shot[key]
    assert str(hit['MPa']) in card['active']
    assert 'Source_Cell_ID\t'+str(hit['source']) in card['probe']
    assert np.allclose(card['view']['center'],center,rtol=0,atol=1e-7)
    assert np.allclose(card['view']['camera'][3:6],center,rtol=0,atol=1e-7)
    assert card['color']['min']==res['stageRange']['p5'] and card['color']['max']==res['stageRange']['p95']
    for tag,cam in [('original',old),('located',card['view']['camera'])]:
        delta=np.array(cam[:3])-cam[3:6]
        hit[tag]={}
        for obj,poly in polys.items():
            loc=vtkStaticCellLocator()
            loc.SetDataSet(poly)
            loc.BuildLocator()
            points=vtkPoints()
            cells=vtkIdList()
            loc.IntersectWithLine(center+delta,center+delta*1.e-6,1.e-8,points,cells,vtkGenericCell())
            hit[tag][obj]=[dict(face=cells.GetId(i),distance=float(np.linalg.norm(center-points.GetPoint(i)))) for i in range(cells.GetNumberOfIds())]
    if key=='min':assert not any(hit['located'].values())
ref=get(Path('paper_evidence/revision/r17/extrema.json'))['Chrome']['minimum']
res['matchesR17']=res['min']['MPa']==ref['expected'] and res['min']['source']==ref['source']
print(json.dumps(res,indent=2))
Path(sys.argv[2]).write_bytes((json.dumps(res,indent=2)+'\n').encode())
