import vtk,numpy as np,pyvista as pv
p=np.array(vtk.vtkQuadraticWedge().GetParametricCoords()).reshape(-1,3)
print(p[:6])
print('VTK unit wedge volume',pv.UnstructuredGrid([6,0,1,2,3,4,5],np.array([13],np.uint8),p).volume)
for mode in ('corner','subdivide'):
 m=pv.read('F:/sim2web_r17_measurements/crankshaft_'+mode+'/crankshaft.vtu')
 for n,ids in m.cells_dict.items():
    a=m.points[ids[:,[0,1,2,3]]]; d=np.linalg.det(a[:,1:]-a[:,0:1])
    print(mode,n,d.min(),d.max(),(d<0).sum())
