"""Contact model of the whole plate change (MuJoCo). Every size comes from cad/params.py and cad/parts.py. The plate is a chain of stiff pieces with springs,
so it sags like a 0.5 mm steel sheet. ASSUMED: magnet pull and how it fades, friction, weights of prints. Units here: mm outside, SI inside."""
import os, re, sys, math, types; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np, mujoco
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cad'))
sys.modules.setdefault('cadquery',types.ModuleType('cadquery'))      # only numbers are needed here, not the drawing program: saves 300 MB in each process
import parts as P
from params import *
ENV=dict(hang=.5,p0=4000.,lam=1.0,mu_bed=.3,mu=.25,mu_rib=.3,sheet=.27,strip=.055,t=.5,jobs=[(100,100,40,129,129,.25)],blanks=2,finished=0,dx=0.,yaw=0.,fast=3.,pull=float(os.environ.get('XLITE_PULL',80)),play=0.,sag=0.,rack=5.,dt=.00025,z_err=0.,pawl_fric=0.)
def pieces(n):
    """Number of stiff pieces of a plate. 5 is fast and overrates the pull (a piece lets go of the magnets all at once), 9 is closer to a real sheet."""
    global N,CUT,SEG_,NG; N=n; CUT=np.linspace(0,258,N+1); SEG_=258/N; NG=max(2,round(20/N))
pieces(int(os.environ.get('XLITE_N',9)))
def b(x0,x1,y0,y1,z0,z1,c='',o=(0,0,0),extra=''):
    return '<geom type="box" class="%s" pos="%.6f %.6f %.6f" size="%.6f %.6f %.6f" %s/>'%(c,((x0+x1)/2-o[0])/1e3,((y0+y1)/2-o[1])/1e3,((z0+z1)/2-o[2])/1e3,(x1-x0)/2e3,(y1-y0)/2e3,(z1-z0)/2e3,extra)
def both(x0,x1,*a,**k): return b(x0,x1,*a,**k)+b(258-x1,258-x0,*a,**k)
RIBV=' '.join('%.6f %.6f %.6f'%((x-129)/1e3,y/1e3,z/1e3) for x in RIB_X for y,z in((RIB_Y[1]-RIB_CUT,-STRIP_B+.5),(RIB_Y[1],-STRIP_B-RIB),(RIB_Y[0],-STRIP_B-RIB),(RIB_Y[0]-RIB,-STRIP_B+.5)))
BUMPV=[' '.join('%.6f %.6f %.6f'%(x/1e3,y/1e3,z/1e3) for x in xs for y,z in((P.BUMP_Y[0]+9,UP),(P.BUMP_Y[0],UP+P.BUMP_H),(P.BUMP_Y[1],UP+P.BUMP_H),(P.BUMP_Y[1]-9,UP))) for xs in((XW,3),(255,258-XW))]
TOOTHV=''.join('<mesh name="tooth%d" vertex="%s"/>'%(x0,' '.join('%.6f %.6f %.6f'%(x/1e3,y/1e3,z/1e3) for x in(x0,x1) for y,z in P.TOOTH)) for x0,x1 in P.TEETH)
def prism(n,pts,x0,x1): return '<mesh name="%s" vertex="%s"/>'%(n,' '.join('%.6f %.6f %.6f'%(x/1e3,y/1e3,z/1e3) for x in(x0,x1) for y,z in pts))
# Pawl and lead of the ledge are ONE convex body each: where two bodies meet, the edge of the sheet digs in a little and catches on the hidden face of the second one, which is not there in reality
_t=[(P.PW[0],UP-5.5),(P.PW[0],UP-.3),(P.PW[0]+4,UP+.5),(P.PW[1]-4,UP+.5),(P.PW[1]-1.2,UP-.8),(P.PW[1],UP-2.2),(P.PW[1],UP-5.5)]; _l=[(Y_WALL-20,UP-4),(Y_WALL-20,UP),(Y_WALL-7,UP),(Y_WALL,UP-.8),(Y_WALL,UP-4)]
TIPV=prism('tip0',_t,0,12-P.PAWL_X)+prism('tip1',_t,246-(258-P.PAWL_X),0)+prism('lead0',_l,XW,3)+prism('lead1',_l,255,258-XW)
_f=[(XW-5,Y_WALL-90),(XW,Y_WALL-90),(XW,Y_WALL-FLARE[0]),(XW-FLARE[1],Y_WALL),(XW-5,Y_WALL)]
TIPV+=''.join('<mesh name="flare%d" vertex="%s"/>'%(i,' '.join('%.6f %.6f %.6f'%((x if i==0 else 258-x)/1e3,y/1e3,z/1e3) for x,y in _f for z in(UP-4,P.TOP+P.FUN_H))) for i in(0,1))
TIPV+=''.join('<mesh name="post%d" vertex="%s"/>'%(i,' '.join('%.6f %.6f %.6f'%((x if i==0 else 258-x)/1e3,y/1e3,z/1e3) for x,y in P.POST_PLAN for z in(-10,P.POST_Z))) for i in(0,1))
class Plant:
    def __init__(s,**env):
        e=s.e=dict(ENV); e.update(env); s.n=1+e['blanks']+e['finished']; ye=TRACK_END-40; X=[]
        # ---- standing parts
        X+=[both(XW,4,ye,Y_CHEEK-2,-4,0,'fix'),both(XW,-3,ye,Y_WALL,P.MID_Z+e['play'],9,'fix'),both(XW,3,ye,Y_WALL-20,UP-4,UP-.05,'fix'),both(XW-5,XW,ye,Y_WALL,-27,UP-4,'fix'),both(XW-5,XW-.05,ye,Y_WALL-60,UP-4,P.TOP,'fix'),both(XW-5,XW,Y_WALL,Y_CHEEK,-27,UP-5.5,'fix'),both(XW,-1.5,ye,P.FUN[1]-.3,P.ROOF+.12,P.TOP,'fix'),both(XW,-1.5,P.FUN[0],Y_WALL,P.ROOF+P.FUN_H,P.TOP+P.FUN_H,'fix')]
        W_=P.FUN[0]-P.FUN[1]; a=math.atan2(P.FUN_H,W_); L=math.hypot(P.FUN_H,W_); cy,cz=(P.FUN[0]+P.FUN[1])/2,P.ROOF+P.FUN_H/2; cy,cz=cy-1.5*math.sin(a),cz+1.5*math.cos(a)
        for x in((XW-1.5)/2,258-(XW-1.5)/2): X.append('<geom type="box" class="fix" pos="%f %f %f" size="%f %f .0015" euler="%f 0 0"/>'%(x/1e3,cy/1e3,cz/1e3,(-1.5-XW)/2e3,L/2e3+.0004,math.degrees(a)))          # overlaps the flat part a little: no edge between the two
        X+=[b(RIB_X[0]+1,RIB_X[1]-1,P.STOP_Y,P.STOP_Y+7,-26,-6.,'fix'),b(-60,320,FACE_Y,8,-BLANKS,-BLANKS+SILL,'fix')]
        X+=['<geom type="mesh" mesh="post%d" class="fix"/>'%i for i in(0,1)]
        X+=['<geom type="mesh" mesh="lead%d" class="fix"/>'%i for i in(0,1)]
        X+=['<geom type="mesh" mesh="flare%d" class="fix"/>'%i for i in(0,1)]
        X+=['<geom type="mesh" mesh="bump%d" class="fix"/>'%i for i in(0,1)]
        for i,sg in enumerate((1,-1)):                       # pawls
            px=P.PAWL_X if sg>0 else 258-P.PAWL_X; x0,x1=(P.PAWL_X,12) if sg>0 else (246,258-P.PAWL_X)
            X.append('<body name="pawl%d" pos="%f 0 %f"><joint name="pawl%d" type="hinge" axis="0 %d 0" range="0 82" damping="1e-5" frictionloss="%g"/>%s</body>'%(i,px/1e3,P.PAWL_Z/1e3,i,-sg,1e-5+e['pawl_fric'],'<geom type="mesh" mesh="tip%d" class="pawl" pos="0 0 %f"/>'%(i,-P.PAWL_Z/1e3)))
        # ---- ladder
        G=[]; y0=P.RAIL_0
        for x0,x1 in P.TEETH: G+=['<geom type="mesh" mesh="tooth%d" class="lad"/>'%x0,b(x0-3,x1+3,y0-P.PULL+13,TOOTH_Y+4,P.PULL_Z,12.2,'lad')]
        G+=[b(1.1,256.9,y0-P.PULL+1,y0-P.PULL+13,P.PULL_Z,P.L_TOP,'lad'),both(RX_,7,y0-P.PULL+3,y0-1,P.PULL_Z,17.2,'lad'),both(-5.4,1,P.RAIL_END,y0,9.4,17.2,'lad')]
        G+=[b(1.1,256.9,y-5,y+5,P.RUNG_Z-e['hang'],P.L_TOP-e['hang'],'lad') for y in P.rail_joints()+[P.RAIL_END+9]]
        for i,y in enumerate(P.feet()):
            for j in(0,1):
                x0=1.4+(P.FOOT_IN if i==0 else 0); x0,x1=(x0,x0+6) if j==0 else (252-x0,258-x0); y=P.feet()[i]+(0 if i or j else P.LEAD); py,pz=y-P.FT[0],P.FT[2]
                G.append('<body name="foot%d%d" pos="%f %f %f"><joint name="foot%d%d" type="hinge" axis="1 0 0" range="0 80" damping="2e-6" frictionloss="1e-5"/>%s%s</body>'%(i,j,(x0+x1)/2e3,py/1e3,pz/1e3,i,j,b(x0,x1,y-P.FT[1]+.2,y-.5,P.FOOT_B,P.FOOT_B+.6,'foot',((x0+x1)/2,py,pz)),b(x0,x1,y-P.FT[1]+.1,y,P.FOOT_B+.5,pz,'foot',((x0+x1)/2,py,pz))))
        # The motor drives the right rail. Left rail, left feet, left tooth and the bump of the switches hang on it with a spring: "rack" N/mm (sim/frame.py calculates more)
        side=([],[])
        for g in G:
            for q in re.findall(r'<body.*?</body>|<geom.*?/>',g): side['tooth%d'%P.TEETH[1][0] in q or 'tooth' not in q and float(re.search(r' pos="(\S+)',q)[1])>.1289].append(q)
        # It lies on its ledges by its weight, 0.4 mm lower than drawn. The inner end can lift until the ribs of both rails meet the upper ledge, and the left rail 0.3 mm more than the right one
        up=UP-4-(P.HOLD[2]-.4)
        X.append('<body name="ladder" pos="0 0 -.0004"><joint name="ladder" type="slide" axis="0 1 0" damping="20"/><joint name="pitch" type="hinge" axis="1 0 0" pos=".129 -.7 .013" limited="true" range="0 %f" damping=".002"/><joint name="roll" type="hinge" axis="0 1 0" pos=".2605 0 .013" limited="true" range="0 %f" damping=".002"/><inertial pos=".129 -.36 .013" mass=".18" diaginertia=".006 .002 .008"/>%s<body name="left"><joint name="left" type="slide" axis="0 1 0" stiffness="%g" damping="%g"/><inertial pos=".129 -.36 .013" mass=".12" diaginertia=".004 .0014 .005"/>%s</body></body>'%(math.degrees(up/(700+P.HOLD[0])),math.degrees(.3/263),''.join(side[1]),e['rack']*1e3,2*math.sqrt(e['rack']*100),''.join(side[0])))
        # ---- bed: moves on rails, driven from outside. Rear stops 1 mm high
        X.append('<body name="bed"><joint name="bed" type="slide" axis="0 0 1"/><inertial pos=".129 .13 0" mass="2" diaginertia=".01 .01 .01"/>%s%s</body>'%(b(1,257,2,258,-9,0,'bed'),b(90,168,266.0,270,-9,1.0,'bed')))
        # ---- plates
        s.job=[]; kh=200e3*258*e['t']**3/12/SEG_*1e-3; S=[]
        for i in range(s.n):
            j=e['jobs'][i%len(e['jobs'])] if i==0 or i>e['blanks'] else None; s.job.append(j)
            body=''
            for k in reversed(range(N)):
                o=(129,CUT[k],0); edge=k==N-1; g=b(0,258,CUT[k],251 if edge else CUT[k+1]-.2,0,PLATE_T,'plate',o,'mass="%f"'%(e['sheet']/N))
                if edge: g+=''.join(b(q,258-q,y0,y1,0,PLATE_T,'plate',o,'mass=".0005"') for q,y0,y1 in((.5,251,254.5),(1.8,254.5,256.5),(4,256.5,258)))      # the rear corners are rounded, 7 mm
                if k==N-1: g+=b(93,165,257,266,0,PLATE_T,'plate',o,'mass=".004"')
                if k==0:
                    m='mass="%f"'
                    g+=b(LIP[0],LIP[1],-LIP_OUT,0,0,PLATE_T,'plate',o,'mass=".006"')+b(-EAR,258+EAR,STRIP_Y[0],STRIP_Y[1],-STRIP_B,STRIP_TOP,'strip',o,m%(e['strip']*.7))+'<geom type="mesh" mesh="rib" class="strip" mass="%f"/>'%(e['strip']*.28)+''.join(b(x+TAB_X[0],x+TAB_X[1],*TAB_Y,-STRIP_B-TAB,-2,'strip',o,m%(e['strip']*.01)) for x in P.FRONT_X)
                if j:
                    w,d,h,cx,cyy,kg=j; lo,hi=max(CUT[k],cyy-d/2),min(CUT[k+1],cyy+d/2)
                    if hi>lo: g+=b(cx-w/2,cx+w/2,lo,hi,PLATE_T,PLATE_T+h,'load',o,'mass="%f"'%(kg*(hi-lo)/d))
                stiff=kh
                if j and k and j[4]-j[1]/2<CUT[k]<j[4]+j[1]/2: stiff=kh*20                 # a print glued across the joint stiffens it
                head='<freejoint name="p%d"/>'%i if k==0 else '<joint name="p%d_%d" type="hinge" axis="1 0 0" stiffness="%f" damping="%f"/>'%(i,k,stiff,.004*math.sqrt(stiff/kh))
                body='<body name="p%d_%d" pos="%s">%s%s%s</body>'%(i,k,'.129 0 0' if k==0 else '0 %f 0'%((CUT[k]-CUT[k-1])/1e3),head,g,body)
            X.append(body)
        xml='''<mujoco><compiler angle="degree"/><option timestep="%g" integrator="implicitfast" cone="elliptic" impratio="5" gravity="0 0 -9.81"/><size memory="64M"/><option><flag multiccd="enable"/></option>
<default><geom solref=".003 1" solimp=".95 .99 .0002" condim="4" friction="%g .001 .0001" contype="0" conaffinity="1"/>
<joint solreflimit=".003 1" solimplimit=".95 .99 .001"/><default class="fix"/><default class="pawl"><geom mass=".003"/></default><default class="lad"><geom mass="0"/></default><default class="foot"><geom mass=".0004"/></default><default class="bed"><geom friction="%g .001 .0001" priority="1"/></default>
<default class="plate"><geom contype="1"/></default><default class="strip"><geom contype="1"/></default><default class="load"><geom contype="0" conaffinity="0"/></default></default>
<asset><mesh name="rib" inertia="convex" vertex="%s"/>%s%s<mesh name="bump0" vertex="%s"/><mesh name="bump1" vertex="%s"/></asset>
<worldbody>%s</worldbody><actuator><position name="drive" joint="ladder" kp="40000" kv="60" forcerange="-%g %g"/><position name="lift" joint="bed" kp="2e6" kv="8000"/></actuator></mujoco>'''%(e['dt'],e['mu'],e['mu_bed'],RIBV,TOOTHV,TIPV,*BUMPV,''.join(X),e['pull'],e['pull'])
        s.m=mujoco.MjModel.from_xml_string(xml); s.d=mujoco.MjData(s.m); m=s.m; s.id=lambda n:mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_BODY,n)
        s.pb=np.array([[s.id('p%d_%d'%(i,k)) for k in range(N)] for i in range(s.n)]); s.qa=[m.jnt_qposadr[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_JOINT,'p%d'%i)] for i in range(s.n)]
        s.bq=m.jnt_qposadr[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_JOINT,'bed')]; s.lq=m.jnt_qposadr[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_JOINT,'ladder')]; s.eq=m.jnt_qposadr[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_JOINT,'left')]; s.pq=[m.jnt_qposadr[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_JOINT,'pawl%d'%i)] for i in(0,1)]
        gx=(np.arange(8)+.5)/8*258-129; gy=(np.arange(NG)+.5)/NG*SEG_; s.gp=np.array([(x,y,0) for x in gx for y in gy])/1e3; s.ga=258*258e-6/N/len(s.gp); s.dk=-1e3/e['lam']; s.fk=-e['p0']*s.ga; s.one=np.ones(len(s.gp))
        s.Z=100.; s.target=0.; s.t_print=s.trace=None; s.log=[]; s.fmax=0.
        w=math.radians(e['yaw'])
        for i in range(s.n):
            if i==0: y,z=-Y_BACK,bed_z(100)
            elif i<=e['blanks']: y,z=-Y_BACK-FEET*i-e.get('row',0.),STRIP_B+.05
            else: y,z=OUT_Y-STRIP_Y[0]-FINISHED*(i-1-e['blanks']),UP+STRIP_B+.05
            q=s.qa[i]; s.d.qpos[q:q+3]=(.129+(e['dx']/1e3 if i else 0),y/1e3,z/1e3); s.d.qpos[q+3:q+7]=(math.cos(w/2),0,0,math.sin(w/2)) if i else (1,0,0,0)
        for i in range(SLOTS):                              # parked, the feet lean on the sheets of the blanks
            for j in(0,1): s.d.qpos[m.jnt_qposadr[mujoco.mj_name2id(m,mujoco.mjtObj.mjOBJ_JOINT,'foot%d%d'%(i,j))]]=.95
        s.d.qpos[s.lq]=-PARK/1e3; s.target=-PARK; s.setbed(); s.d.qpos[s.bq]=s.d.ctrl[1]; mujoco.mj_forward(m,s.d); s.run(.3)
    def setbed(s): s.d.ctrl[1]=(bed_z(s.Z)+s.e['z_err'])/1e3
    def magnets(s):
        d=s.d; zb=d.qpos[s.bq]; d.xfrc_applied[:]=0; k=[i for i in range(s.n) if d.qpos[s.qa[i]+1]>-.27 and d.qpos[s.qa[i]+2]-zb<.2]
        if not k: return
        B=s.pb[k].ravel(); p=d.xpos[B]; R=d.xmat[B]; r=s.gp; h=(p[:,2]-zb)[:,None]+R[:,6:7]*r[:,0]+R[:,7:8]*r[:,1]
        if h.min()>.012: return
        ry=R[:,3:4]*r[:,0]+R[:,4:5]*r[:,1]; rx=R[:,0:1]*r[:,0]+R[:,1:2]*r[:,1]; y=p[:,1:2]+ry
        f=np.exp(h.clip(0)*s.dk)*((y>.002)&(y<.258)&(h>-.003)&(h<.012))*s.fk; c=d.xipos[B]-p
        d.xfrc_applied[B,2]=f@s.one; d.xfrc_applied[B,3]=((ry-c[:,1:2])*f)@s.one; d.xfrc_applied[B,4]=-((rx-c[:,0:1])*f)@s.one
    def tick(s,n=1):
        for _ in range(n):
            s.magnets(); s.setbed(); s.d.ctrl[0]=s.target/1e3; mujoco.mj_step(s.m,s.d); s.fmax=max(s.fmax,abs(s.d.actuator_force[0]))
            if s.trace is not None and int(s.d.time/s.e['dt'])%100==0: s.trace.append((s.d.time,s.Z,s.ladder())+tuple(s.plate(i)[1:4] for i in range(s.n)))
    def run(s,t): s.tick(int(t/s.e['dt']))
    # ---- what the machine can do
    def bed(s,Z,v=10.):
        dt=s.e['dt']; v=v*s.e['fast']
        while abs(Z-s.Z)>1e-6: s.Z+=max(-v*dt,min(v*dt,Z-s.Z)); s.tick()
        s.run(.1)
    def go(s,y,v=25.,stop=None):
        """Ladder to y. Ends when it is there, or when it hangs back by more than 6 mm: blocked. To a switch it goes like the board: 3 mm further after the click, or until its length is used up."""
        dt=s.e['dt']; v=v*s.e['fast']
        if y in(0,-PARK,-STROKE):
            o=1 if y>s.target else -1; end=s.target+o*(340 if abs(y-s.target)>100 else 66); seen=False
            while (end-s.target)*o>0:
                s.target+=o*v*dt; s.tick()
                if abs(s.target-s.ladder())>6: s.target=s.ladder(); s.run(.05); return False
                if not seen and (s.bump()-y)*o>-2.5: seen=True; end=s.target+3*o
            s.run(.1); return seen
        while abs(y-s.target)>1e-6:
            s.target+=max(-v*dt,min(v*dt,y-s.target)); s.tick()
            if abs(s.target-s.ladder())>6: s.target=s.ladder(); s.run(.05); return False
        s.run(.1); return abs(s.ladder()-y)<1.5
    def motor(s,on=True):
        """Off: only the detent of the motor and the gears hold the ladder, about 6 N. It can be pushed."""
        f=s.e['pull'] if on else 6.; s.m.actuator_forcerange[0]=(-f,f)
        if on: s.target=s.ladder()
    def hook(s):
        """Out until the teeth press on the hook rib with 10 N, 7 mm at the most; then the motor goes off."""
        s.m.actuator_forcerange[0]=(-10,10); y=s.target
        while y-s.target<HOOK and abs(s.target-s.ladder())<.6: s.target-=25*s.e['fast']*s.e['dt']; s.tick()
        s.motor(False); s.target=s.ladder(); s.run(.05)
    def ladder(s): return s.d.qpos[s.lq]*1e3
    def bump(s): return (s.d.qpos[s.lq]+s.d.qpos[s.eq])*1e3      # on the left rail
    def plate(s,i):
        """x, y, z of the front edge's middle, yaw in degrees, pitch in degrees, height of the rear edge."""
        q=s.d.qpos[s.qa[i]:s.qa[i]+7]; R=s.d.xmat[s.pb[i,0]].reshape(3,3); B=s.pb[i,N-1]; r=s.d.xpos[B]+s.d.xmat[B].reshape(3,3)@np.array((0,SEG_/1e3,0))
        return q[0]*1e3-129,q[1]*1e3,q[2]*1e3,math.degrees(math.atan2(R[1,0],R[0,0])),math.degrees(math.asin(R[2,1])),r[2]*1e3
    def pawls(s): return [math.degrees(s.d.qpos[q]) for q in s.pq]
    def switches(s):
        y=s.bump(); o={k:-2.6<(y-v)*(1 if k=='in' else -1)<9 for k,v in(('in',0),('park',-PARK),('out',-STROKE))}; o.update(left=False,right=False,exit=False,full=False)
        for i in range(s.n):
            B=s.pb[i,0]; R=s.d.xmat[B].reshape(3,3); p=s.d.xpos[B]; w=lambda x,yy,z:(p+R@(np.array((x-129,yy,z))/1e3))*1e3
            for n,x in zip(('left','right'),P.FRONT_X):
                a=w(x,TAB_Y[1],-STRIP_B-RIB/2)
                if -12<a[2]<-1 and P.BAR_Y-1.5<a[1]<P.BAR_Y+5: o[n]=True
            for n,Y in(('exit',P.EXIT_Y),('full',P.FULL_Y)):
                f=w(262,STRIP_Y[0],0); r=w(262,STRIP_Y[1],0)
                if f[1]-.3<Y<r[1] and f[2]>UP-1: o[n]=True
        return o
RX_=1.1
