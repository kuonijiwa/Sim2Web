"""Run with Abaqus Python 2.7. Preserve instance and node order of the publication exporter."""
from __future__ import print_function
from odbAccess import openOdb
import numpy as np
import sys
db=openOdb(sys.argv[1],readOnly=True)
rows=[]; nodes=[]; kinds=[]; offsets=[0]
for name,inst in db.rootAssembly.instances.items():
    if name=="ASSEMBLY": continue
    ix={}
    for node in inst.nodes:
        ix[node.label]=len(nodes);nodes.append(tuple(node.coordinates))
    for elem in inst.elements:
        kinds.append(elem.type)
        rows.extend(ix[i] for i in elem.connectivity)
        offsets.append(len(rows))
np.savez(sys.argv[2],points=np.array(nodes),connectivity=np.array(rows),offsets=np.array(offsets),types=np.asarray(kinds,dtype="S12"))
db.close()
print(len(nodes),len(kinds))
