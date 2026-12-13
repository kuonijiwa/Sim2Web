"""Run with ParaView pvpython. 'check' uses native filter for all source cells."""
from pathlib import Path
import json,sys,time,zipfile
import numpy as np
from paraview import simple as pv,servermanager
from vtk.util.numpy_support import vtk_to_numpy
job=json.loads(Path(sys.argv[1]).read_text(encoding="utf8"))
mode=sys.argv[2];dest=Path(sys.argv[3]);dest.mkdir(exist_ok=True,parents=True)
reader=pv.XMLUnstructuredGridReader(FileName=[job["source"]]);reader.UpdatePipeline()
data=reader
if mode not in ("check","check_default") and job["void"]:
    mag=pv.PythonCalculator(Input=data,ArrayAssociation="Cell Data",ArrayName="absmax",Expression="max(abs(inputs[0].CellData['Stress']), axis=1)")
    data=pv.Threshold(Input=mag,Scalars=["CELLS","absmax"],LowerThreshold=job["threshold"],UpperThreshold=1e300,ThresholdMethod="Between")
data.UpdatePipeline()
vtk_order=["XX","YY","ZZ","XY","YZ","XZ"]
columns=[job["order"].index(k) for k in vtk_order]
if mode not in ("default","check_default"):
    perm=pv.ProgrammableFilter(Input=data)
    perm.Script="import numpy as np\nfrom vtk.util.numpy_support import vtk_to_numpy,numpy_to_vtk\noutput.VTKObject.ShallowCopy(inputs[0].VTKObject)\na=vtk_to_numpy(inputs[0].VTKObject.GetCellData().GetArray('Stress'))\nb=numpy_to_vtk(np.ascontiguousarray(a[:,%r]),deep=True)\nb.SetName('Stress')\noutput.VTKObject.GetCellData().AddArray(b)"%columns
    perm.UpdatePipeline();data=perm
principal=pv.TensorPrincipalInvariants(Input=data);principal.CellTensors=["Stress"];principal.UpdatePipeline()
vector=pv.Calculator(Input=principal,AttributeType="Point Data",ResultArrayName="Displacement_Magnitude",Function='mag("Displacement")')
surf=pv.ExtractSurface(Input=vector)
view=pv.CreateView("RenderView");rep=pv.Show(surf,view);pv.ColorBy(rep,("POINTS","Displacement_Magnitude"));view.ResetCamera()
for axis,positions in job["sections"].items():
    for value in positions:
        cut=pv.Slice(Input=vector)
        norm=[0,0,0];norm["xyz".index(axis)]=1
        origin=[0.,0.,0.];origin["xyz".index(axis)]=value
        cut.SliceType.Normal=norm;cut.SliceType.Origin=origin
        rep=pv.Show(cut,view);pv.ColorBy(rep,("POINTS","Displacement_Magnitude"))
scene=dest/"scene.vtkjs"
pv.ExportView(str(scene),view=view)
from vtkmodules.web.vtkjs_helper import addDataToViewer
addDataToViewer(str(scene),job["glance"])
