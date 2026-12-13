from bench import *
import pyvista as pv,numpy as np,re
info={}
for engine in ('Chrome','Edge','Firefox'):
    rec=json.loads((OUT/f'web/A_{engine}_1.result.json').read_text())
    meshes={f:pv.read(TEMP/'A/site'/f.lstrip('/')) for f in rec['firstFiles'] if f.endswith('.vtp')}
    info[engine]={}
    for name,field,cell in [('minimum','Stress_Min_Principal',True),('maximum','TotalDisplacement',False)]:
        values=[]
        for f,m in meshes.items():
            if not cell and '/sections/' not in f:continue
            arr=(m.cell_data if cell else m.point_data)[field]
            idx=int(np.argmin(arr) if cell else np.argmax(arr))
            values.append((float(arr[idx]),idx,f))
        val,idx,f=(min(values) if cell else max(values))
        m=meshes[f]
        ids=np.flatnonzero((m.cell_data if cell else m.point_data)[field]==val)
        owners=m.cell_data["Source_Cell_ID"][ids if cell else [i for j in ids for i in m.point_cell_ids(int(j))]]
        observed=rec[name]
        source=int(re.search(r"Source_Cell_ID\s+(\d+)",observed).group(1))
        info[engine][name]=dict(expected=val,source=source,location=f,value_ok=str(val) in observed,owner_ok=bool(source in owners))
save(OUT/'extrema.json',info)
assert all(v['value_ok'] and v['owner_ok'] for rec in info.values() for v in rec.values())
