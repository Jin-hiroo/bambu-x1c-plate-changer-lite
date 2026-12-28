"""Is every part of the assembly in the print list, the right way round and often enough? A left part turned about is not a right one.
Usage: python match.py     Compares the drawings that check.py puts together with the files that build.py writes (parts.PRINT)."""
import sys, itertools, numpy as np, trimesh
import check as C, parts as P
from build import lay, mesh, OUT
BOUGHT=('printer','switch','motor','free','plate')      # drawn, but not printed. "plate" is a bought plate with a printed strip
ELSEWHERE={'strip':P.SLOTS+2,'foot_pad':2,'box':1,'motor_pinion':1}      # printed, but not compared (not drawn in the assembly, or turned there by an odd angle): how many are needed
TURNS=[t for t in(np.array([[s*(j==p) for j in range(3)] for p,s in zip(o,q)],float) for o in itertools.permutations(range(3)) for q in itertools.product((1,-1),repeat=3)) if np.linalg.det(t)>0]
def moments(m):
    """Volume, and the second and third moments about the middle of the weight. The third ones tell a part from its mirror picture."""
    V=0; q=[]
    for v,f in m:
        a=v.astype(float)[f]; vol=np.einsum('ij,ij->i',a[:,0],np.cross(a[:,1],a[:,2]))/6; c=a.sum(1)/4; V+=vol.sum()
        q+=[(-.8*vol,c)]+[(.45*vol,c*2/3+p/3) for p in(a[:,0]*1.,a[:,1]*1.,a[:,2]*1.,np.zeros_like(c))]      # exact up to the third power
    w=np.concatenate([x for x,_ in q]); p=np.concatenate([x for _,x in q]); p=p-(w[:,None]*p).sum(0)/w.sum()
    return V,np.einsum('n,ni,nj->ij',w,p,p),np.einsum('n,ni,nj,nk->ijk',w,p,p,p)
def far(a,b):
    """How much b differs from a in the best of the 24 ways of turning it: 0 = the same part."""
    if abs(a[0]-b[0])>.003*a[0]: return 1.
    n2=np.linalg.norm(a[1]); r=(n2/a[0])**.5; n3=a[0]*r**3
    return min(np.linalg.norm(t@b[1]@t.T-a[1])/n2+np.linalg.norm(np.einsum('ia,jb,kc,abc->ijk',t,t,t,b[2])-a[2])/n3 for t in TURNS)
def main():
    C.load(2); made={}; left={n:q[1] for n,q in P.PRINT.items()}; bad=0
    for n,q in P.PRINT.items():
        s=q[0](); made[n]=moments(C.mesh(s)); m=mesh(lay(s,q[2])); a=moments([(m.vertices,m.faces)])
        try: t=trimesh.load(OUT+'/stl/%s.stl'%n); b=moments([(t.vertices,t.faces)]); d=abs(a[0]-b[0])/a[0]+np.linalg.norm(a[1]-b[1])/np.linalg.norm(a[1])+np.linalg.norm(a[2]-b[2])/(a[0]*(np.linalg.norm(a[1])/a[0])**1.5)
        except Exception as e: d=str(e)
        if isinstance(d,str) or d>.002: print('%s.stl is not what the drawing shows (%s): run build.py'%(n,d)); bad+=1
    for n,k in ELSEWHERE.items():
        if left[n]<k: print('%s: %d printed, %d needed'%(n,left[n],k)); bad+=1
        left[n]-=k
    for k in C.SH:
        if k.split()[0] in BOUGHT: continue
        g=C.M[k].to_mesh(); a=moments([(g.vert_properties[:,:3],g.tri_verts)])
        d=sorted((far(a,b),n) for n,b in made.items()); fit=[n for x,n in d if x<.004]; n=next((n for n in fit if left[n]>0),None)
        if n: left[n]-=1; print('%-20s %-24s %.5f   next: %s %.3f'%(k,n,dict((n,x) for x,n in d)[n],*[(n,x) for x,n in d if n not in fit][0]))
        else: print('%-20s NO FILE FITS%s. Nearest: %s, %.4f off'%(k,' (all of %s are used up)'%fit if fit else '',d[0][1],d[0][0])); bad+=1
    for n,k in left.items():
        if k: print('%s: %d printed too many'%(n,k)); bad+=1
    print('parts without a fitting file, or files without a part: %d'%bad); return bad
if __name__=='__main__': sys.exit(bool(main()))
