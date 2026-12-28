"""Writes the files to print (out/stl, already turned the right way up), STEP files, the whole assembly, and out/print_list.md.
Usage: python build.py [name ...]     Change params.py first if your printer measures differently."""
import os, re, math, sys, time, numpy as np, trimesh, shapely, shapely.affinity, cadquery as cq
from multiprocessing import Pool
import parts as P
from params import *
H=os.path.dirname(os.path.abspath(__file__)); OUT=H+'/out'; RHO=1.27
def lay(s,turns):
    for ax,deg in turns: s=s.rotate((0,0,0),{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax],deg)
    b=s.val().BoundingBox(); return s.translate((-(b.xmin+b.xmax)/2,-(b.ymin+b.ymax)/2,-b.zmin))
def mesh(s,tol=.03):
    v,t=s.val().tessellate(tol,.2); m=trimesh.Trimesh([p.toTuple() for p in v],t,process=False); m.merge_vertices(digits_vertex=4); return m
def grams(m,note):
    """Walls 0.45 mm wide plus infill; a slicer will differ by some percent."""
    w,i=int(re.search(r'(\d+) walls',note)[1]),int(re.search(r'(\d+) %',note)[1])/100; shell=min(m.volume,m.area*w*.45*.9); return RHO*(shell+(m.volume-shell)*i)/1000
def overhang(m):
    """Area that hangs with less than 40 degrees to the bed and does not lie on it, and the area that lies on the bed."""
    n=m.face_normals; z=m.triangles_center[:,2]; a=m.area_faces; return a[(n[:,2]<-math.cos(math.radians(40)))&(z>.3)].sum(),a[(n[:,2]<-.99)&(z<.05)].sum()
def in_the_air(m,step=.4):
    """Places that cannot be printed without support. Every slice must stand on the one below: (height, area) of what begins in the air, and
    (height, depth) of shelves that grow out of a wall by more than 2 mm at once and end in the air. What is held on opposite sides is a bridge and may stay;
    a shelf in a corner is not one."""
    def alone(u,held):
        """How far the worst point of u is from what holds it. A point through which a straight line runs from support to support is held by that bridge."""
        x0,y0,x1,y1=u.bounds; near=held.buffer(.06); free=[]; ok=[]
        for x in np.arange(x0+.2,x1,max(.8,(x1-x0)/25)):
            for y in np.arange(y0+.2,y1,max(.8,(y1-y0)/25)):
                c=shapely.Point(x,y)
                if not u.contains(c) or c.distance(held)+1.3*step<=2: continue
                for a in np.arange(0,math.pi,math.pi/12):
                    l=shapely.LineString([(x-300*math.cos(a),y-300*math.sin(a)),(x+300*math.cos(a),y+300*math.sin(a))]).intersection(u)
                    l=next((g for g in getattr(l,'geoms',[l]) if g.distance(c)<.01),None)
                    if l is not None and all(near.contains(shapely.Point(q)) for q in(l.coords[0],l.coords[-1])): ok.append(c); break
                else: free.append(c)
        firm=shapely.union_all([held]+ok); return max((c.distance(firm)+1.3*step for c in free),default=0.)
    z=np.arange(.2,m.bounds[1][2],step); o=[]; shelf=[]; old=None
    for h,p in zip(z,m.section_multiplane([0,0,0],[0,0,1],z)):
        if p is None: old=None; continue
        T=p.metadata['to_3D']; q=[shapely.affinity.affine_transform(g,[T[0,0],T[0,1],T[1,0],T[1,1],T[0,3],T[1,3]]) for g in p.polygons_full]
        if old is not None: o+=[(round(float(h),1),round(g.area,1)) for g in q if g.area>.5 and g.intersection(old).area<.05]
        if old is not None:
            held=old.buffer(1.3*step)
            for u in getattr(shapely.union_all(q).difference(held),'geoms',[shapely.union_all(q).difference(held)]):
                if u.area<2 or u.buffer(.05).intersection(held).is_empty: continue
                d=alone(u,held)
                if d>2: shelf.append((round(float(h),1),'%.1f mm deep'%d))
        old=shapely.union_all(q)
    return o+shelf
def corner(m):
    """Does it lie over the front left corner, which the X1 Carbon keeps free (x 0 to 18, y 0 to 28), when it stands in the middle of the bed of 256 mm?"""
    e=m.vertices[m.edges_unique][:,:,:2]+128; e=e[(e[:,:,0].min(1)<18)&(e[:,:,1].min(1)<28)]; return bool(len(e)) and shapely.intersects(shapely.linestrings(e),shapely.box(0,0,18,28)).any()
def one(name):
    f,count,turns,note=P.PRINT[name]; s=lay(f(),turns); b=s.val().BoundingBox(); m=mesh(s); assert m.is_watertight,name; m.export(OUT+'/stl/%s.stl'%name); cq.exporters.export(s,OUT+'/step/%s.step'%name)
    return (name,count,b.xlen,b.ylen,b.zlen,note,grams(m,note))+overhang(m)+(in_the_air(m)+(['%d SEPARATE PIECES'%n] if (n:=len(s.solids().vals()))!=1 else []),corner(m))
def assembly():
    import check as C
    a=cq.Assembly()
    for k in C.SH:
        if k!='printer' and not k.startswith('free '): a.add(C.SH[k][0](),name=k.replace(' ','_'))
    a.save(OUT+'/assembly.step')
def job(n): return assembly() if n=='assembly' else one(n)
def main():
    t=time.time(); only=sys.argv[1:]
    for d in('stl','step'): os.makedirs(OUT+'/'+d,exist_ok=True)
    n=only or list(P.PRINT)+['assembly']
    with Pool(int(os.environ.get('XLITE_JOBS',4))) as p: rows=[r for r in p.map(job,sorted(n,key=lambda k:k!='assembly'),chunksize=1) if r]
    rows.sort(key=lambda r:list(P.PRINT).index(r[0])); total=sum(r[1]*r[6] for r in rows); big=[r[0] for r in rows if max(r[2:4])>250 or r[4]>250 or r[10]]; air=[r[0] for r in rows if r[9]]
    for r in rows: print('%-20s x%-2d %5.1f x %5.1f x %5.1f  %5.1f g  hanging %5.0f mm2  on bed %5.0f mm2  in the air: %s'%(r[:5]+r[6:9]+(r[9] or 'no',)))
    if not only:
        with open(OUT+'/print_list.md','w',encoding='utf8',newline='\n') as h:
            h.write('# Print list for %d places (%d jobs)\n\nPETG, 0.2 mm layers. Files lie the right way up and already stand diagonally where they are longer than the bed. No support anywhere. Weights are estimates.\n\n| File | How many | Size, mm | Settings | Grams each |\n|---|---|---|---|---|\n'%(SLOTS,SLOTS+1))
            for r in rows: h.write('| %s.stl | %d | %.0f x %.0f x %.0f | %s | %.0f |\n'%(r[0],r[1],r[2],r[3],r[4],r[5],r[6]))
            h.write('\nTogether about %.0f g of filament, %d pieces.\n'%(total,sum(r[1] for r in rows)))
    print('total %.0f g; too big or in the corner of the cutter: %s; in the air: %s  (%.0f s)'%(total,big or 'none',air or 'none',time.time()-t)); return bool(big or air)
if __name__=='__main__': sys.exit(main())
