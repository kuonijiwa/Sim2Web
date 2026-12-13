"""Stream a standards-compliant raw-appended VTU, one z plane at a time. Length headers are UInt64."""
import sys,struct,time,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import numpy as np
import yaml
out=Path(__file__).parent
def generate(key,shape):
    nx,ny,nz=shape;NN=(nx+1)*(ny+1)*(nz+1);NC=nx*ny*nz
    definitions=[("u","Float32",3,NN),("s","Float32",6,NC),("void","UInt8",1,NC),("Points","Float64",3,NN),("connectivity","Int32",8,NC),("offsets","Int32",1,NC),("types","UInt8",1,NC)]
    tags=[];offset=0;lengths=[]
    for name,dtype,dim,count in definitions:
        length=dim*count*{"Float32":4,"Float64":8,"UInt8":1,"Int32":4}[dtype]
        extra=' '.join('ComponentName%d="%s"'%(j,v) for j,v in enumerate(["XX","YY","ZZ","XY","YZ","XZ"])) if name=="s" else ""
        nc=('NumberOfComponents="%d"'%dim) if name in ("u","s","Points") else ""
        tags.append('<DataArray type="%s" Name="%s" %s %s format="appended" offset="%d"/>'%(dtype,name,nc,extra,offset))
        offset+=8+length;lengths.append(length)
    header=('<?xml version="1.0"?>\n<VTKFile type="UnstructuredGrid" version="1.0" byte_order="LittleEndian" header_type="UInt64"><UnstructuredGrid><Piece NumberOfPoints="%s" NumberOfCells="%s"><PointData>%s</PointData><CellData>%s%s</CellData><Points>%s</Points><Cells>%s%s%s</Cells></Piece></UnstructuredGrid><AppendedData encoding="raw">_'%(NN,NC,*tags))
    dest=TEMP/"scale"/key;dest.mkdir(parents=True,exist_ok=True)
    path=dest/"grid.vtu"
    start=time.perf_counter()
    with path.open("wb") as f:
        f.write(header.encode())
        for (name,dtype,dim,count),length in zip(definitions,lengths):
            f.write(struct.pack("<Q",length));begin=f.tell()
            nodal=name in ("u","Points"); dx=nx+int(nodal);dy=ny+int(nodal)
            x=np.tile(np.arange(dx),dy);y=np.repeat(np.arange(dy),dx)
            for z in range(nz+int(nodal)):
                if name=="Points":a=np.column_stack([x,y,np.full(len(x),z)]).astype("<f8")
                elif name=="u":a=np.column_stack([1e-4*x,2e-4*y,-3e-4*(nz-z+x/nx)]).astype("<f4")
                elif name=="s":
                    zz=np.full(len(x),-.02*(nz-z-.5));a=np.column_stack([.7*zz,.8*zz,zz,.001*x/nx,.002*y/ny,.003*x/nx]).astype("<f4")
                elif name=="void":a=((abs(x+.5-nx/2)<nx/10)&(abs(y+.5-ny/2)<ny/10)&(z>nz/2)).astype("u1")
                elif name=="connectivity":
                    p=x+(nx+1)*(y+(ny+1)*z);s=(nx+1)*(ny+1)
                    a=(p[:,None]+np.array([0,1,nx+2,nx+1,s,s+1,s+nx+2,s+nx+1])).astype("<i4")
                elif name=="offsets":a=8*(np.arange(len(x),dtype="<i4")+z*len(x)+1)
                else:a=np.full(len(x),12,dtype="u1")
                f.write(a.tobytes())
            assert f.tell()-begin==length
        f.write(b'</AppendedData></VTKFile>')
    cfg=dict(schema="sim2web-config/1",title="Synthetic scale "+key,input={"stages":[{"file":path.name,"name":"final"}]},fields={"displacement":{"name":"u","unit":"m"},"stress":{"name":"s","unit":"MPa","order":"from_file"}},geometry={"primary":"exterior","exterior":{"enabled":True,"split_by_group":False},"excavation":{"enabled":True,"strategy":"field","void_field":"void"}},sections={"placement":"explicit","axes":["x","y","z"],"positions":{k:[n*f+.375 for f in [.25,.5,.75]] for k,n in zip("xyz",shape)},"min_points":0},output={"dir":"site"})
    (dest/"case.yaml").write_text(yaml.safe_dump(cfg),encoding="utf8")
    save(out/(key+"_source.json"),dict(shape=shape,points=NN,cells=NC,bytes=path.stat().st_size,write_seconds=time.perf_counter()-start))
if __name__=="__main__":
    generate("5M",(170,170,173));generate("10M",(215,215,216))
