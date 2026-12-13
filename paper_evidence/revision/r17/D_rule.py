from bench import *
from sim2web.config import load_config
from sim2web.geometry import enclosed_faces,inner_boundary
import pyvista as pv, numpy as np, vtk
cfg=load_config(ROOT/'examples'/NAMES['D']/'sim2web.yaml')
m=pv.read(cfg.resolved_stages()[0].file)
m.clear_data()
m.cell_data['Source_Cell_ID']=np.arange(m.n_cells)
one=json.loads((OUT/'caseD.json').read_text())['new_only'][0]
boundary=inner_boundary(m,cfg.geometry.excavation.contact_tolerance)
q=boundary.extract_cells(boundary.cell_data['Source_Cell_ID']==one['source']).extract_surface()
centroid=np.mean(one['points'],axis=0)
sel=np.linalg.norm(q.cell_centers().points-centroid,axis=1)<1e-5
assert sel.sum()==1
face=q.extract_cells(sel).extract_surface()
v=face.get_cell(0).points.astype(float)
c=v.mean(axis=0)
normal=face.compute_normals(cell_normals=True,point_normals=False,consistent_normals=False,auto_orient_normals=False).cell_data['Normals'][0].astype(float)
points=np.vstack([c,.5*(v+c)])
delta=.02*np.sqrt(face.area)
sample=pv.PolyData(np.vstack([points+normal*delta,points-normal*delta]))
probe=vtk.vtkProbeFilter()
probe.SetInputData(sample)
probe.SetSourceData(m)
probe.ComputeToleranceOff()
probe.SetTolerance(m.length*1e-9)
probe.SetFindCellStrategy(vtk.vtkCellLocatorStrategy())
probe.Update()
s=pv.wrap(probe.GetOutput())
save(OUT/'D_rule.json',dict(source=one['source'],points=v.tolist(),offset=delta,legacy_hits=s['vtkValidPointMask'].tolist(),legacy_cells=s.cell_data['Source_Cell_ID'].tolist() if 'Source_Cell_ID' in s.cell_data else s.point_data['Source_Cell_ID'].tolist(),sampled_drop=bool(enclosed_faces(face,m,coverage='sampled')[0]),full_drop=bool(enclosed_faces(face,m,coverage='full')[0])))
