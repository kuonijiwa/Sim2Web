"""Record defaults shown by native ParaView filters, outside the timed workflows."""
import json,sys
from pathlib import Path
from paraview import simple as p
job=json.loads(Path(sys.argv[1]).read_text())
reader=p.XMLUnstructuredGridReader(FileName=[job["source"]]);reader.UpdatePipeline()
data=reader
ops=["Open source VTU"]
defaults={}
def change(label,before,after):
    defaults[label]=[before,after]
    if before!=after:ops.append(label)
if job["void"]:
    c=p.PythonCalculator(Input=reader);ops.append("Apply Python Calculator")
    change("Choose Cell Data",str(c.ArrayAssociation),"Cell Data")
    change("Set absmax array name",str(c.ArrayName),"absmax")
    change("Enter absmax expression",str(c.Expression),"max(abs(inputs[0].CellData['Stress']), axis=1)")
    c.ArrayAssociation="Cell Data";c.ArrayName="absmax";c.Expression="max(abs(inputs[0].CellData['Stress']), axis=1)";c.UpdatePipeline()
    q=p.Threshold(Input=c);ops.append("Apply Threshold")
    change("Choose absmax",list(q.Scalars),["CELLS","absmax"]);q.Scalars=["CELLS","absmax"]
    change("Select Between",str(q.ThresholdMethod),"Between")
    change("Change lower threshold",float(q.LowerThreshold),job["threshold"])
    change("Change upper threshold",float(q.UpperThreshold),1e300)
    q.ThresholdMethod="Between";q.LowerThreshold=job["threshold"];q.UpperThreshold=1e300;q.UpdatePipeline();data=q
principal=p.TensorPrincipalInvariants(Input=data);ops.append("Apply Tensor Principal Invariants")
change("Select Stress",list(principal.CellTensors),["Stress"]);principal.CellTensors=["Stress"];principal.UpdatePipeline()
vector=p.Calculator(Input=principal);ops.append("Apply Calculator")
change("Choose Point Data",str(vector.AttributeType),"Point Data");vector.AttributeType="Point Data"
change("Name displacement magnitude",str(vector.ResultArrayName),"Displacement_Magnitude");vector.ResultArrayName="Displacement_Magnitude"
change("Enter vector magnitude",str(vector.Function),'mag("Displacement")');vector.Function='mag("Displacement")';vector.UpdatePipeline()
view=p.CreateView("RenderView")
surface=p.ExtractSurface(Input=vector);surface.UpdatePipeline();rep=p.Show(surface,view);ops.append("Apply Extract Surface")
change("Set surface colour",list(rep.ColorArrayName),["POINTS","Displacement_Magnitude"])
# All cuts take the same vector dataset as input. Inspect actual initial properties.
cut=p.Slice(Input=vector);cut.UpdatePipeline();rep=p.Show(cut,view)
normal=list(cut.SliceType.Normal);origin=list(cut.SliceType.Origin);color=list(rep.ColorArrayName)
defaults["slice"]={"normal":normal,"origin":origin,"color":color}
for axis,positions in job["sections"].items():
    for val in positions:
        tag=axis+"="+str(val);ops.append(tag+" apply Slice")
        target=[0.,0.,0.];target["xyz".index(axis)]=1.
        if normal!=target:ops.append(tag+" set plane normal")
        org=[0.,0.,0.];org["xyz".index(axis)]=val
        if origin!=org:ops.append(tag+" set plane origin")
        if color!=["POINTS","Displacement_Magnitude"]:ops.append(tag+" select display array")
ops+=["Export scene","Choose Glance template"]
# GUI Apply is included in the 'apply filter' action. Reorder adds one filter and one script parameter.
Path(sys.argv[2]).write_text(json.dumps(dict(surface_faces=surface.GetDataInformation().GetNumberOfCells(),defaults=defaults,default=ops,corrected=ops[:ops.index("Apply Tensor Principal Invariants")]+["Apply Programmable Filter","Set permutation script"]+ops[ops.index("Apply Tensor Principal Invariants"):],note="Reorder is applied to the retained input before invariants. Optional camera reset excluded."),indent=2))
