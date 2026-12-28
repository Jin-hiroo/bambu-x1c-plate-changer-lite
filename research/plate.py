import json,trimesh,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
m=trimesh.load('../x1c/reference/bbl-3dp-X1.stl');print(m.bounds,m.is_watertight)
z=m.bounds[:,2].mean();s=m.section([0,0,1],[0,0,z]);f,a=plt.subplots(2,1,figsize=(20,10))
for e in s.discrete:
    for k in a:k.plot(e[:,0],e[:,1],'k-')
    if np.ptp(e[:,0])<60:print('hole',e[:,:2].min(0).round(1),e[:,:2].max(0).round(1),len(e))
a[0].set_xlim(-5,265);a[0].set_ylim(-15,30);a[1].set_xlim(-5,265);a[1].set_ylim(235,270)
for k in a:k.set_aspect(1);k.grid()
plt.tight_layout();plt.savefig('research/plate.png',dpi=60)
