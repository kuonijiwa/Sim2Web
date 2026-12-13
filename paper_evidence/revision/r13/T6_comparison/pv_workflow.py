"""Run with ParaView pvpython. 'check' uses native filter for all source cells."""
from pathlib import Path
import json,sys,time,zipfile
import numpy as np
from paraview import simple as pv,servermanager
from vtk.util.numpy_support import vtk_to_numpy
job=json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
mode=sys.argv[2];dest=Path(sys.argv[3]);dest.mkdir(exist_ok=True,parents=True)
ops=[]
def op(action):
    ops.append(action)
def write(name,data):
    (dest/name).write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
start=time.perf_counter()
reader=pv.XMLUnstructuredGridReader(FileName=[job["source"]]);reader.UpdatePipeline()
op("Open source VTU")
data=reader
if mode not in ("check","check_default") and job["void"]:
    mag=pv.PythonCalculator(Input=data,ArrayAssociation="Cell Data",ArrayName="absmax",Expression="max(abs(inputs[0].CellData['Stress']), axis=1)")
    data=pv.Threshold(Input=mag,Scalars=["CELLS","absmax"],LowerThreshold=job["threshold"],UpperThreshold=1e300,ThresholdMethod="Between")
    ops.extend(["Apply Python Calculator","Choose Cell Data","Set output name absmax","Enter absmax expression","Apply Threshold","Choose absmax","Set threshold mode","Set lower bound","Set upper bound"])
data.UpdatePipeline()
vtk_order=["XX","YY","ZZ","XY","YZ","XZ"]
columns=[job["order"].index(k) for k in vtk_order]
t=time.perf_counter()
if mode not in ("default","check_default"):
    perm=pv.ProgrammableFilter(Input=data)
    perm.Script="import numpy as np\nfrom vtk.util.numpy_support import vtk_to_numpy,numpy_to_vtk\noutput.VTKObject.ShallowCopy(inputs[0].VTKObject)\na=vtk_to_numpy(inputs[0].VTKObject.GetCellData().GetArray('Stress'))\nb=numpy_to_vtk(np.ascontiguousarray(a[:,%r]),deep=True)\nb.SetName('Stress')\noutput.VTKObject.GetCellData().AddArray(b)"%columns
    perm.UpdatePipeline();data=perm
    ops.extend(["Apply Programmable Filter","Enter permutation script"])
reorder_seconds=time.perf_counter()-t
principal=pv.TensorPrincipalInvariants(Input=data);principal.CellTensors=["Stress"];principal.UpdatePipeline()
ops.extend(["Apply Tensor Principal Invariants","Choose Stress"])
if mode in ("check","check_default"):
    original=vtk_to_numpy(servermanager.Fetch(reader).GetCellData().GetArray("Stress")).copy()
    # Keep VTK datasets alive while using NumPy views.
    output=servermanager.Fetch(principal);cd=output.GetCellData()
    vals=np.column_stack([vtk_to_numpy(cd.GetArray("Stress - Sigma "+str(i))) for i in (3,2,1)])
    reference=np.empty_like(vals,dtype="float64")
    for j in range(0,len(vals),50000):
        s=original[j:j+50000][:,columns]
        m=np.empty((len(s),3,3))
        for ix,(a,b) in enumerate([(0,0),(1,1),(2,2),(0,1),(1,2),(0,2)]):m[:,a,b]=m[:,b,a]=s[:,ix]
        reference[j:j+len(s)]=np.linalg.eigvalsh(m)
    error=np.abs(vals-reference)
    np.save(str(dest/"native.npy"),vals)
    false_tension=int(np.count_nonzero((vals[:,2]>0)&(reference[:,2]<=0)))
    write("check.json",dict(cells=len(vals),false_tensile_cells=false_tension,order=job["order"],max_abs_native=error.max(axis=0).tolist(),max_abs_mpa=(error.max(axis=0)*job["to_MPa"]).tolist(),unit=job["unit"],reorder_seconds=reorder_seconds,operations=ops))
    sys.exit(0)
vector=pv.Calculator(Input=principal,AttributeType="Point Data",ResultArrayName="Displacement_Magnitude",Function='mag("Displacement")')
surf=pv.ExtractSurface(Input=vector)
view=pv.CreateView("RenderView");rep=pv.Show(surf,view);pv.ColorBy(rep,("POINTS","Displacement_Magnitude"));view.ResetCamera()
ops.extend(["Apply Calculator","Enter result array name","Enter vector magnitude expression","Apply Extract Surface","Choose magnitude for surface colour","Reset camera"])
for axis,positions in job["sections"].items():
    for value in positions:
        cut=pv.Slice(Input=vector)
        norm=[0,0,0];norm["xyz".index(axis)]=1
        origin=[0.,0.,0.];origin["xyz".index(axis)]=value
        cut.SliceType.Normal=norm;cut.SliceType.Origin=origin
        rep=pv.Show(cut,view);pv.ColorBy(rep,("POINTS","Displacement_Magnitude"))
        ops.extend(["Apply Slice","Set normal "+axis,"Set origin "+str(value),"Choose magnitude for slice colour"])
scene=dest/"scene.vtkjs"
pv.ExportView(str(scene),view=view)
from vtkmodules.web.vtkjs_helper import addDataToViewer
addDataToViewer(str(scene),job["glance"])
elapsed=time.perf_counter()-start
ops.extend(["Export scene","Choose Glance HTML template"])
html=scene.with_suffix(".html")
assert html.stat().st_size>scene.stat().st_size
with zipfile.ZipFile(scene) as z:
    actors=json.loads(z.read("index.json"))["scene"]
    fields=[];with_principal=0;with_displacement=0
    for a in actors:
        index=json.loads(z.read(a[a["type"]]["url"]+"/index.json"))
        names=[r["data"]["name"] for r in index.get("cellData",{}).get("arrays",[])]
        if {"Stress - Sigma 1","Stress - Sigma 2","Stress - Sigma 3"}.issubset(names):with_principal+=1
        if "Displacement_Magnitude" in [r["data"]["name"] for r in index.get("pointData",{}).get("arrays",[])]:with_displacement+=1
write("pack.json",dict(seconds_open_to_html=elapsed,reorder_seconds=reorder_seconds,html_bytes=html.stat().st_size,actors=len(actors),actors_with_principals=with_principal,actors_with_displacement=with_displacement,operations=ops))
