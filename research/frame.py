"""Sections of Bambu's P1P frame mesh (CC BY 4.0), to see the door opening. Prints free x ranges; writes pictures."""
import trimesh, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
m=trimesh.load('../x1c/cad/ref/p1p_frame.stl'); print(m.bounds)
def seg(o,n): return trimesh.intersections.mesh_plane(m,n,o)
fig,ax=plt.subplots(2,2,figsize=(18,16))
for a,(o,n,i,j,t) in zip(ax.flat,[((0,0,60),(0,0,1),0,1,'z=60 (exit level)'),((0,0,200),(0,0,1),0,1,'z=200'),((190,0,0),(1,0,0),1,2,'x=190'),((0,8,0),(0,1,0),0,2,'y=8')]):
    s=seg(o,n)
    for p,q in s: a.plot([p[i],q[i]],[p[j],q[j]],'k',lw=.7)
    a.set_aspect('equal'); a.set_title(t); a.grid(alpha=.4)
ax[0,0].set_ylim(-5,120); ax[0,1].set_ylim(-5,120); ax[1,0].set_xlim(-5,120); ax[1,0].set_ylim(0,120)
plt.tight_layout(); plt.savefig('research/frame.png',dpi=70)
