"""Collision check of the drawn parts over a whole plate change. Usage: python check.py [stage ...]
Volumes in mm3; overlaps below 0.5 mm3 count as touching. Stages: static screws ladder rise peel out feed lay row feet wait stop click.
Screws: with 3.0 mm shafts and heads of 5.5 x 3 mm against all that moves; against the parts that they hold (stage "screws") with 2.6 mm,
because they cut their thread into holes of 2.7 mm."""
import os, sys, time, inspect, hashlib, pickle, numpy as np, manifold3d as m3, trimesh, cadquery as cq
from multiprocessing import Pool
import parts as P
from params import *
H=os.path.dirname(os.path.abspath(__file__))
def mesh(s,tol=.03):
    o=[]
    for so in s.solids().vals():
        v,t=so.tessellate(tol,.25); q=trimesh.Trimesh(np.array([p.toTuple() for p in v]),np.array(t),process=False); q.merge_vertices(digits_vertex=4); q.update_faces(q.nondegenerate_faces())
        o.append((q.vertices.astype(np.float32),q.faces.astype(np.uint32)))
    return o
def solid(m):
    o=m3.Manifold()
    for v,f in m:
        o=o+m3.Manifold(m3.Mesh(v,f))
    return o
def shapes():
    """name: (function, group). Groups: s = stands still, l = ladder, and single ones."""
    S={}; mir=P.mir; f=lambda n,g,q: S.__setitem__(n,(q,g))
    f('front wall left','s',P.front_wall); f('front wall right','s',lambda:mir(P.front_wall(True)))
    for i in range(1,N_WALLS+1):
        f('wall left %d'%i,'s',lambda i=i:P.wall(i)); f('wall right %d'%i,'s',lambda i=i:mir(P.wall(i,True)))
        y=P.wall_span(i)[1]; f('tie %d'%i,'s',lambda y=y:P.tie(y)); f('joint plate left %d'%i,'s',lambda y=y:P.joint_plate(y)); f('joint plate right %d'%i,'s',lambda y=y:mir(P.joint_plate(y)))
    f('front bar','s',P.front_bar)
    for n,q in(('left',lambda s:s),('right',mir)):
        f('pawl block '+n,'s',lambda q=q:q(P.pawl_block())); f('anchor '+n,'s',lambda q=q,n=n:q(P.anchor(n=='right'))); f('pawl '+n,'pawl',lambda q=q:q(P.pawl()))
    for n in P.SW_AT: f('holder '+n,'s',lambda n=n:P.holder_ladder(n)); f('switch '+n,'s',lambda n=n:P.half(P.ref_board(P.plane_ladder(n),True),n))
    for n in P.SW_AT: f('free '+n,'free',lambda n=n:P.half(P.ref_board(P.plane_ladder(n),tip=SW_CLICK+.8),n))
    for n,x in zip(('left','right'),P.FRONT_X): f('switch '+n,'s',lambda x=x:P.ref_board(P.plane_front(x),True))
    for n,y in dict(exit=P.EXIT_Y,full=P.FULL_Y).items(): f('holder '+n,'s',lambda y=y:P.holder_top(y)); f('switch '+n,'s',lambda y=y:P.ref_board(P.plane_top(y),True))
    f('printer','s',P.ref_printer); f('gear','s',lambda:P.gear().rotate((0,0,0),(0,0,1),GEAR_TURN).translate((P.GEAR_X,P.GEAR_Y,0))); f('drive bracket','s',P.drive_bracket); f('gear cap','s',P.gear_cap); f('axle','s',P.axle); f('motor','s',P.ref_motor)
    f('motor pinion','s',lambda:P.motor_pinion().rotate((0,0,0),(0,0,1),PINION_TURN).translate((*P.MOTOR,0)))
    f('tie outer end','s',lambda:P.tie(P.wall_span(N_WALLS)[0]))
    for i in range(P.N_RAIL): f('rail left %d'%i,'l',lambda i=i:P.rail(i)); f('rail right %d'%i,'l',lambda i=i:mir(P.rail(i,True)))
    f('puller','l',P.puller); f('rung end','l',P.rung_end)
    for i in range(len(P.braces())): f('brace %d'%i,'l',lambda i=i:P.brace(i))
    for i,y in enumerate(P.rail_joints()): f('rung %d'%i,'l',lambda y=y:P.rung(y))
    for i,y in enumerate(P.feet()):
        f('foot left %d'%i,'foot',lambda y=y,d=0 if i else P.LEAD:P.foot(y).translate((0,d,0))); f('foot right %d'%i,'foot',lambda y=y:mir(P.foot(y)))
    f('plate','plate',lambda:P.ref_plate().union(P.strip())); return S
# the wheels stand so that a tooth of one meets a gap of the other (0 deg = a tooth points along +x)
import math
GEAR_TURN=180+15.0                                              # the rack has a tooth at GEAR_Y when the ladder is in: there the pinion needs a gap
_a=math.degrees(math.atan2(P.MOTOR[1]-P.GEAR_Y,P.MOTOR[0]-P.GEAR_X)); PINION_TURN=180+_a+15-((_a-GEAR_TURN)%(360/P.BIG_N))*P.BIG_N/P.PIN_N
SH=shapes(); M={}
def needs(f,seen):
    """Source of a function with everything it uses from parts.py and params.py: the name under which its mesh is kept."""
    o=[]; code=[f.__code__]; g=f.__globals__
    while code:
        c=code.pop(); o.append(c.co_code.hex()+repr([k for k in c.co_consts if not hasattr(k,'co_code')])+repr(c.co_names))
        for k in c.co_consts:
            if hasattr(k,'co_code'): code.append(k)
        for n in c.co_names:
            for w in(g,vars(P)):
                if n in w and n not in seen:
                    seen.add(n); v=w[n]
                    if inspect.isfunction(v): o+=needs(v,seen)
                    elif isinstance(v,(int,float,str,tuple,list,dict)): o.append(n+repr(v))
    for v in f.__defaults__ or (): o+=needs(v,seen) if inspect.isfunction(v) else [repr(v)]
    for c in f.__closure__ or (): v=c.cell_contents; o+=needs(v,seen) if inspect.isfunction(v) else [repr(v)]
    return o
CACHE=os.path.join(os.environ.get('TEMP','/tmp'),'xlite_mesh')
def file(k): return CACHE+'/'+hashlib.md5('|'.join(needs(SH[k][0],set())+[inspect.getsource(mesh)]).encode()).hexdigest()+'.pkl'
def one(k):
    f=file(k); m=mesh(SH[k][0]()); pickle.dump(m,open(f+'.%d'%os.getpid(),'wb')); os.replace(f+'.%d'%os.getpid(),f); return k
def twin(k):
    """A right part that is the mirror picture of a left one needs no drawing."""
    n=k.replace('right','left'); return n if n!=k and k.split()[0] in('joint','pawl','foot') and k!='foot right 0' else None
def load(procs=4):
    os.makedirs(CACHE,exist_ok=True); todo=[k for k in SH if not twin(k) and not os.path.exists(file(k))]
    if len(todo)>3:
        with Pool(procs) as p: list(p.imap_unordered(one,todo))
    else: [one(k) for k in todo]
    for k in SH:
        try: M[k]=M[twin(k)].translate((-MID,0,0)).mirror((1,0,0)).translate((MID,0,0)) if twin(k) else solid(pickle.load(open(file(k),'rb')))
        except Exception as e: raise SystemExit('%s cannot be used: %s'%(k,e))
    return len(todo)
def rod(at,to,d,a,b):
    """Cylinder of diameter d from a to b along the direction "to"."""
    m=m3.Manifold.cylinder(b-a,d/2,d/2,24).translate((0,0,a)); x,y,z=to
    if x: m=m.rotate((0,90*x,0))
    elif y: m=m.rotate((-90*y,0,0))
    elif z<0: m=m.rotate((180,0,0))
    return m.translate(at)
def screws(d,key=0):
    """One body for every group: {name: (where, body)}. key: instead of the screws the room for a straight key in front of each head."""
    o={}
    for n,w,at,to,L in P.screws():
        q=rod(at,to,3.2,-3-key,-3.05) if key else rod(at,to,d,0,L)+rod(at,to,5.5,-3,0); n=('key ' if key else 'screws ')+n; o[n]=(w,o[n][1]+q if n in o else q)
    return o
def g(*gs): return {k:M[k] for k,(f,q) in SH.items() if q in gs}
def hit(a,b):
    p,q=a.bounding_box(),b.bounding_box()
    if any(p[i]>=q[i+3] or q[i]>=p[i+3] for i in range(3)): return 0,None
    r=a^b; v=r.volume(); return (v,[round(x,1) for x in r.bounding_box()]) if v>.5 else (0,None)
class Rep:
    def __init__(s,stage): s.stage=stage; s.w={}; s.n=0
    def pair(s,tag,A,B,ok=()):
        for a,ma in A.items():
            for b,mb in B.items():
                if a==b: continue
                s.n+=1; v,bb=hit(ma,mb)
                if v and not any(x in a and y in b or x in b and y in a for x,y in ok) and v>s.w.get((a,b),(0,))[0]: s.w[a,b]=(round(v,1),tag,bb)
    def text(s): return ['%-7s %6d pairs, %s'%(s.stage,s.n,'clear' if not s.w else '%d CLASHES'%len(s.w))]+['   %s / %s: %.1f mm3 at %s, box %s'%(a,b,*v) for (a,b),v in s.w.items()]
mv=lambda d,x=0,y=0,z=0: {k:m.translate((x,y,z)) for k,m in d.items()}
def turn(m,deg,x,z): return m.translate((-x,0,-z)).rotate((0,deg,0)).translate((x,0,z))
def pawls(deg):
    return {'pawl left':turn(M['pawl left'],-deg,P.PAWL_X,P.PAWL_Z),'pawl right':turn(M['pawl right'],deg,2*MID-P.PAWL_X,P.PAWL_Z)}
def plate(x=0,y=-Y_BACK,z=0,name='plate',tilt=0.):
    """z: height of the plate's underside. tilt: degrees, rear lower, about the strip's lower inner edge."""
    m=M['plate']
    if tilt: m=m.translate((0,-STRIP_Y[1],STRIP_B)).rotate((-tilt,0,0)).translate((0,STRIP_Y[1],-STRIP_B))
    return {name:m.translate((x,y,z))}
SEAT=(('gear','rail right'),('motor pinion','gear'),('motor pinion','motor'),('gear','bracket'),('switch','holder'),('switch','front bar'))      # teeth and shafts that are drawn in contact, boards that sit in their trays
LOWZ=STRIP_B+.05; UPZ=UP+STRIP_B+.05
def over(a):
    """So high the bump on the upper ledge lifts a strip whose outer face stands at y = a."""
    b=a+STRIP_Y[1]-STRIP_Y[0]; f=lambda y:np.interp(y,[P.BUMP_Y[1]-9,P.BUMP_Y[1],P.BUMP_Y[0],P.BUMP_Y[0]+9],[0,P.BUMP_H,P.BUMP_H,0]); return max(f(y) for y in np.linspace(a,b,40))+.1
def feet_lift(d,deg):
    o={}
    for i,y in enumerate(P.feet()):
        for n in('foot left %d'%i,'foot right %d'%i): a=y-P.FT[0]+(P.LEAD if n=='foot left 0' else 0); o[n]=d[n].translate((0,-a,-P.FT[2])).rotate((deg,0,0)).translate((0,a,P.FT[2]))
    return o
def stage(n):
    load(2); r=Rep(n); S=g('s'); L=g('l','foot'); full=screws(3.0)
    if n=='screws':                                                   # everything at rest: does each sit in its hole, does its head find a seat, can a key reach it?
        A={**S,**pawls(0),**L}; T={k:m for k,(w,m) in screws(2.6).items()}; k=list(T)
        r.pair('at rest',T,A,(('screws motor','motor'),('screws pawl axle','pawl left'),('screws pawl axle','pawl right')))
        for i,a in enumerate(k): r.pair('at rest',{a:T[a]},{b:T[b] for b in k[i+1:]})
        r.pair('key',{k:m for k,(w,m) in screws(0,18).items()},{k:m for k,m in A.items() if k not in('printer','anchor left','anchor right') and not k.startswith(('pawl ','foot '))})
        return r.text(),len(r.w)
    S.update({k:m for k,(w,m) in full.items() if w=='s'}); L.update({k:m for k,(w,m) in full.items() if w=='l'}); W={**S,**pawls(0)}
    if n=='static':
        S=g('s'); L=g('l','foot'); k=list(S)
        out=m3.Manifold.cube((258+2*BED_SIDE,258+BED_FRONT,130+BLANKS)).translate((-BED_SIDE,-BED_FRONT,-BLANKS)); bed={'bed at any height%s'%t:out.translate((d,0,0)) for d,t in((-1.5,', to the left'),(0,''),(1.5,', to the right'))}; r.pair('bed',bed,{k:m for k,m in {**W,**mv(L,0,-PARK)}.items() if k!='printer'})
        for i,a in enumerate(k): r.pair('at rest',{a:S[a]},{b:S[b] for b in k[i+1:]},SEAT)
        k=list(L)
        for i,a in enumerate(k): r.pair('ladder in itself',{a:L[a]},{b:L[b] for b in k[i+1:]})
        r.pair('pawls',pawls(0),S)
        for d in(20,40,60,75): r.pair('pawls up %d'%d,pawls(d),S)
    if n=='ladder':
        T={**W}; pitch=math.pi*1.5
        for y in np.arange(0,-STROKE-2,-6.0):
            for x in(-.35,.35):
                q=mv(L,x,y); r.pair('ladder at %.0f, %+.1f'%(y,x),q,{k:v for k,v in T.items() if k!='gear'})
        for n,p in dict(zip(P.SW_AT,(0,-PARK,-STROKE))).items():                                       # nothing but the bump may press a lever so far that it clicks (drawn 0.8 mm before that)
            for y in np.arange(0,-STROKE-2,-2.0):
                if abs(p-y)>14: r.pair('ladder at %.0f'%y,mv(L,-.35,y),{'lever '+n:M['free '+n]})
        for i in range(8):                                              # teeth of pinion and rack: a whole pitch
            y=-i*pitch/8*(1); t=GEAR_TURN; gm=M['gear'].translate((-P.GEAR_X,-P.GEAR_Y,0)).rotate((0,0,-math.degrees(y/9.0))).translate((P.GEAR_X,P.GEAR_Y,0)); r.pair('rack %.1f'%y,mv(L,0,y),{'gear':gm})
        near={k:m for k,m in L.items() if 'right' in k}; still=M['gear'].translate((-P.GEAR_X,-P.GEAR_Y,0))
        for y in np.arange(.8,-STROKE-2,-.8): r.pair('gear turns %.1f'%y,mv(near,0,y),{'gear':still.rotate((0,0,-math.degrees(y/9.0))).translate((P.GEAR_X,P.GEAR_Y,0))},(('gear','rail right'),))
    if n=='feed':                                                     # between its two ledges the sheet hangs through: does its leading edge pass over the front bar? 2.5 mm in the middle is twice what a heavy flat sheet does
        hang=m3.Manifold()
        for x in range(9,249,8): q=2.5*(1-((x-129)/129)**2); hang+=m3.Manifold.cube((8.1,266-20 if 93<=x<165 else 258-20,PLATE_T+q)).translate((x,20,-q))
        for y in np.arange(-FEET,.1,3.0): r.pair('hanging sheet %.0f'%y,{'sheet':hang.translate((0,-Y_BACK+y,0))},{k:v for k,v in S.items() if 'printer' not in k})
    if n=='wait':                                                    # ladder goes out over blanks that wait, as drawn, lying on its ledge, and worn or hanging through
        B={**plate(1,-Y_BACK-FEET,LOWZ,'blank 1'),**plate(-1,-Y_BACK-2*FEET,LOWZ,'blank 2')}; K={k:m for k,m in L.items() if not k.startswith('foot')}
        C={**plate(1,-Y_BACK-FEET,LOWZ,'blank 1',1.1),**plate(-1,-Y_BACK-2*FEET,LOWZ,'blank 2',1.1)}      # their sheets hang through and tip the strips up to the middle ledge
        # the puller is left out here on purpose: it is the bar that presses a tilted strip down again, touching it with slanted edges (sim/swap.py has that contact; TEST_PLAN 3 looks whether a blank is dragged)
        for y in np.arange(0,-STROKE-1,-3.0): r.pair('over tilted strips %.0f'%y,{k:m for k,m in mv(K,0,y,-.75).items() if k!='puller'},C)
        for z in(0,-.4,-.75):
            for y in np.arange(0,-STROKE-1,-3.0): r.pair('ladder out %.0f, %.1f lower'%(y,-z),mv(K,0,y,z),B)
        for y in np.arange(0,-STROKE-1,-12.0): r.pair('ladder on its ledge %.0f'%y,mv(L,.3,y,-.35),{k:v for k,v in W.items() if k!='gear'})
    if n=='stop':                                                     # a switch "in" that never clicks: the ladder runs against its stop before anything of it comes under the bed
        q={k:m for k,m in L.items() if k!='foot right 0'}; bed={'bed':m3.Manifold.cube((258+2*BED_SIDE,258+BED_FRONT+TRACK,130+BLANKS)).translate((-BED_SIDE,-BED_FRONT-TRACK,-BLANKS))}; v=[]      # the track stands TRACK too far in
        for x in(-.35,.35):
            y=0
            while y<9 and not hit(M['puller'].translate((x,y,-.4)),S['front wall right'])[0]: y+=.1
            v.append(round(y,1)); r.pair('ladder at its stop',mv(L,x,y-.1,-.35),{**{k:m for k,m in W.items() if k!='gear'},**bed})
            if not 1.5+1<y<4: r.w['stop','puller']=(9,'%.1f mm beyond'%y,None)
        print('the ladder meets its stop %s mm beyond its place'%v)
    if n=='click':                                                    # where the drawn levers click, coming from the side from which the ladder comes
        rail=M['rail left 0'].translate((0,0,0)); v=[]
        for q,goal,o in(('in',0,1),('park',-PARK,-1),('out',-STROKE,-1)):
            c=mesh(P.half(P.ref_board(P.plane_ladder(q),tip=SW_CLICK),q)); c=solid(c); y=goal-o*15
            while (y-goal)*o<6 and not hit(rail.translate((0,y,0)),c)[0]: y+=o*.25
            v.append(round((y-goal)*o,1))
            if not -4<v[-1]<-1.5: r.w['switch '+q,'ladder']=(9,'clicks %.1f mm before its goal, it should be 2.6'%-v[-1],None)
            for d in(-P.ADJ_L,P.ADJ_L): r.pair('holder moved %+.1f'%d,mv({a:S[a] for a in('holder '+q,'switch '+q)},0,d),{a:b for a,b in S.items() if q not in a.split()})
        y=-PARK-6; c=solid(mesh(P.half(P.ref_board(P.plane_ladder('park'),tip=SW_CLICK),'park')))      # and where "park" lets go on the way in
        while not hit(rail.translate((0,y,0)),c)[0]: y+=.25
        while hit(rail.translate((0,y,0)),c)[0]: y+=.25
        reach=v[0]-y; print('from "park" letting go to "in" clicking: %.1f mm (config.json, "reach")'%reach)
        if abs(reach-50)>1.5: r.w['switch park','switch in']=(9,'%.1f mm apart instead of 50'%reach,None)
        r.stage='click'; print('switches click so far before the goal: in %s, park %s, out %s mm'%tuple(-x for x in v))
    if n=='rise':                                                     # new plate goes up with the bed, ladder parked
        Q=mv(L,0,-PARK)
        for x in(-1,0,1):
            for y in(-Y_BACK-.7,-Y_BACK+.7):
                for z in np.arange(LOWZ,130,3.0):
                    if y>-Y_BACK and z<STRIP_B+RIB: continue           # the front bar does not let it stand there
                    p=plate(x,y,z); deg=0
                    top=z+STRIP_TOP; low=z-STRIP_B
                    if low<UP+30 and top>UP-5.5:                      # the pawl leans on the strip
                        for deg in np.arange(0,86,3):
                            if not any(hit(m,p['plate'])[0] for m in pawls(deg).values()): break
                        else: deg=-1
                    if deg==-1: r.w['pawl','plate']=(9,'z %.0f'%z,None); continue
                    if deg>78: r.w['pawl stands too steep','%d'%deg]=(9,'z %.0f x %d'%(z,x),None)
                    r.pair('plate rises %.0f'%z,p,{**S,**Q,**pawls(deg)})
    if n=='peel':                                                     # plate comes down onto the pawls, ladder in; then the bed goes on
        for x in(-1,1):
            for y in(-Y_BACK-.7,TRACK):                               # the first plate lies on its stops (y = 0), and the track stands TRACK too far out
                for z in [*np.arange(130,UPZ+.55,-3.0),UPZ+.55]: r.pair('plate comes down %.0f'%z,plate(x,y,z),{**W,**L})
                for d in(-NEAR,NEAR+1.0):                             # TEST_PLAN 2b sets the ladder to 0 to 1.0 inside of its drawn place, and it may differ by NEAR from there before the queue stops (change.py); it lies on its ledge
                    for z in np.arange(UPZ+16,UPZ+.5,-.25): r.pair('plate comes down %.2f, ladder %+.1f'%(z,d),plate(x,y,z),{'puller':M['puller'].translate((0,d,-.4))})
                for t in np.arange(0,11,1.0): r.pair('peeled %.0f deg'%t,plate(x,y,UPZ+.5,tilt=t),{**W,**L})
    if n=='out':
        for y in np.arange(0,-STROKE-1,-4.0):
            for x in(-1,1):
                a=OUT_Y+STROKE+y; lift=over(min(0,a)); lift+=.5*(y>-20); r.pair('out %.0f'%y,plate(x,min(-Y_BACK,a-STRIP_Y[0]-lift*LEAN-.1),UPZ+lift),{**W,**mv(L,0,y)})
    if n in('feed','lay'): L['foot left 0']=L['foot left 0'].translate((0,-P.LEAD,0))      # while it pushes, the left side of the ladder is behind
    if n=='feed':
        for y in np.arange(-STROKE+4,.1,4.0):
            for x in(-1,1): r.pair('feed %.0f'%y,{**plate(x,-Y_BACK+y,LOWZ),**plate(-x,-Y_BACK+y-FEET,LOWZ,'plate 2')},{**W,**{k:v for k,v in mv(L,0,y).items()}})
    if n=='lay':
        for z in np.arange(LOWZ,LOWZ+.6,.25): r.pair('lay %.1f'%z,plate(0,-Y_BACK,z),{**W,**L})
        for y in(-1,-5,-10,-20,-30,-40): r.pair('park %d'%y,plate(0,-Y_BACK,LOWZ),{**W,**mv(L,0,y)})
    if n=='row':                                                      # full row above, ladder goes back in below it; row is pushed on
        F={}
        for i in range(SLOTS): F.update(plate((-1)**i,OUT_Y-STRIP_Y[0]-FINISHED*i-.1,UPZ,'finished %d'%i))
        r.pair('row stands',F,W); r.pair('row stands close',{'finished %d'%i:plate((-1)**i,OUT_Y-STRIP_Y[0]-(FINISHED-8)*i-.1,UPZ)['plate'] for i in range(SLOTS)},W,(('switch exit','finished'),('switch full','finished')))
        for y in np.arange(-STROKE,.1,5.0): r.pair('ladder under the row %.0f'%y,F,mv(L,0,y))
        for d in np.arange(0,FINISHED,12.0): r.pair('row pushed %.0f'%d,{'finished':M['plate'].translate((1,OUT_Y-STRIP_Y[0]-d if SLOTS>1 else OUT_Y-STRIP_Y[0],UPZ))},W,(('switch exit','finished'),('switch full','finished')))
    if n=='feet':                                                     # foot swings over a blank and falls behind it
        ft={k:M[k] for k in L if k.startswith('foot')}; rl=g('l')
        for deg in(0,15,30,45,55): r.pair('foot up %d'%deg,feet_lift(ft,deg),rl)
        up=feet_lift(ft,55)['foot left 0'].bounding_box()[2]; print('foot up by 55 deg: lowest point %.1f, strip top %.1f'%(up,STRIP_B+STRIP_TOP))
        if up<STRIP_B+STRIP_TOP+.3: r.w['foot','strip']=(9,'does not clear the strip',None)
        # the last blank at both ends of its marks: the last pair of feet swings down behind it when the ladder is out, also after a way that was 0.5 short
        for m in marks(SLOTS):
            for d in(0,.5):
                for deg in np.arange(56,-1,-2.0): r.pair('foot falls behind the last blank at %.0f, %.0f deg, way %.1f short'%(m,deg,d),mv(feet_lift(ft,deg),0,-STROKE+d,-.4),{'last blank':plate(0,-m-STRIP_Y[0],LOWZ)['plate']})
        r.pair('foot up over walls',feet_lift(ft,55),W)
    return r.text(),len(r.w)
STAGES="static screws ladder rise peel out feed lay row feet wait stop click".split()
if __name__=='__main__':
    t=time.time(); n=load(); print('%d parts drawn, %.0f s'%(n,time.time()-t),flush=True); a=sys.argv[1:] or STAGES; bad=0
    with Pool(int(os.environ.get('XLITE_JOBS',4))) as p:
        for x,b in p.imap(stage,a): print('\n'.join(x),flush=True); bad+=b
    print('unexpected clashes: %d  (%.0f s)'%(bad,time.time()-t)); sys.exit(bool(bad))
