"""How stiff is the ladder? The motor drives its right rail only: how far does the left one stay behind, and how far is the right one pushed away from the gear?
The ladder seen from above as a frame of beams (idea and first version: the reviewer of review/mechanics_2.md). Rails touch the walls only from inside, after GAP.
Usage: python frame.py          prints the table and fails if a limit is not kept. CALCULATED: printed PETG is taken with 1900 N/mm2, screwed joints with half the stiffness of a solid one."""
import os, sys, math, types; os.environ.setdefault('OPENBLAS_NUM_THREADS','1'); sys.modules.setdefault('cadquery',types.ModuleType('cadquery')); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cad'))
import numpy as np, parts as P
from params import *
E=1900.; GAP=.4; WALLK=60.                         # N/mm2; mm of air beside each rail; N/mm: a wall gives way under a rail
XL,XR=-2.5,260.5                                    # middle of the rails
def section(rects):
    """Area and stiffness against bending sideways. rects: x0, x1, height."""
    A=sum((b-a)*h for a,b,h in rects); c=sum((b-a)*h*(a+b)/2 for a,b,h in rects)/A; return A,sum(h*(b-a)**3/12+(b-a)*h*((a+b)/2-c)**2 for a,b,h in rects)
RAIL=dict(L=section([(P.RB,1,3.4),(P.RU,1,4.4)]),R=section([(P.RB+2.35*P.GEAR_M,1,7.8)]))      # the right one without its teeth
class Frame:
    def __init__(s,braces=True,e=E):
        s.N=[]; s.i={}; s.el=[]; s.e=e; T=P.ladder_ties(); D=P.braces() if braces else []; h=P.L_TOP-P.RUNG_Z-.3
        ys={P.RAIL_0,P.RAIL_END,*np.linspace(P.RAIL_END,P.RAIL_0,40)}; bars=[((a+7 if n=='puller' else a+9 if n=='rung_end' else (a+b)/2),14. if n=='puller' else 10.,P.L_TOP-P.PULL_Z if n=='puller' else h,a,b) for n,a,b in T]
        for y,w,t,a,b in bars: ys|={y,a,b}
        for r in D: ys|={r[0],r[1]}
        s.ys=sorted({round(float(y),2) for y in ys})
        for k,x in(('L',XL),('R',XR)):
            for a,b in zip(s.ys,s.ys[1:]): s.beam((k,a),(x,a),(k,b),(x,b),RAIL[k][0],RAIL[k][1]+(500. if any(q[3]-.01<=a and b<=q[4]+.01 for q in bars) else 0))      # between the lugs of a rung the rail is thick
        for y,w,t,a,b in bars:
            y=round(y,2); p=[('L',y)]+[(y,x) for x in(75.,129.,183.)]+[('R',y)]; X=[XL,75.,129.,183.,XR]
            for j in range(4): s.beam(p[j],(X[j],y),p[j+1],(X[j+1],y),w*t,t*w**3/12*(.5 if j in(0,3) else 1))
        for yl,yr in D: s.beam(('L',round(yl,2)),(XL,yl),('R',round(yr,2)),(XR,yr),P.BRACE_W*h*.5,h*P.BRACE_W**3/12*.5)
    def node(s,k,at):
        if k not in s.i: s.i[k]=len(s.N); s.N.append(at)
        return s.i[k]
    def beam(s,a,pa,b,pb,A,I): s.el.append((s.node(a,pa),s.node(b,pb),A,I))
    def near(s,k,y): return s.i[(k,min(s.ys,key=lambda q:abs(q-y)))]
    def solve(s,loads,pin,away=0.,lip=True):
        """loads: (node, force in y). pin: y of the gear on the right rail. away: force there that pushes the rail from the gear. Returns the displacements."""
        n=3*len(s.N); K=np.zeros((n,n)); F=np.zeros(n)
        for a,b,A,I in s.el:
            (xa,ya),(xb,yb)=s.N[a],s.N[b]; L=math.hypot(xb-xa,yb-ya); c,q=(xb-xa)/L,(yb-ya)/L; u,v=s.e*A/L,s.e*I/L**3
            k=np.array([[u,0,0,-u,0,0],[0,12*v,6*v*L,0,-12*v,6*v*L],[0,6*v*L,4*v*L*L,0,-6*v*L,2*v*L*L],[-u,0,0,u,0,0],[0,-12*v,-6*v*L,0,12*v,-6*v*L],[0,6*v*L,2*v*L*L,0,-6*v*L,4*v*L*L]])
            r=np.array([[c,q,0],[-q,c,0],[0,0,1]]); T=np.zeros((6,6)); T[:3,:3]=T[3:,3:]=r; d=[3*a,3*a+1,3*a+2,3*b,3*b+1,3*b+2]; K[np.ix_(d,d)]+=T.T@k@T
        for i,f in loads: F[3*i+1]+=f
        g=s.near('R',pin); K[3*g+1,3*g+1]+=1e5; F[3*g]-=away; act=set()
        for _ in range(80):
            k,f=K.copy(),F.copy(); k[range(0,n,3),range(0,n,3)]+=1e-6 if act else 1e-2
            for i,side in act:
                q=WALLK if side!='lip' else 400.; k[3*i,3*i]+=q; f[3*i]+=q*(GAP if side=='R' else -GAP if side=='L' else -P.LIP_AIR)
            u=np.linalg.solve(k,f); new={(i,w) for (w,y),i in s.i.items() if w in('L','R') and (u[3*i]<-GAP if w=='L' else u[3*i]>GAP)}
            if lip: new|={(s.near('R',pin+d),'lip') for d in(-20,0,20) if u[3*s.near('R',pin+d)]<-P.LIP_AIR}
            if new==act: break
            act=new
        return u
    def feed(s,F,pin):
        """The feet push the blanks, F/2 on each side at the first foot: how far is the left one behind? (Sizes only, so the direction does not matter.)"""
        y=P.FOOT_Y0-P.FT[0]; u=s.solve([(s.near('L',y),-F/2),(s.near('R',y),-F/2)],pin); return abs(u[3*s.near('L',y)+1]-u[3*s.near('R',y)+1])
    def pull(s,F,pin,lip=True):
        """Both teeth pull F: how far does the rail go away from the gear?"""
        y=round(P.RAIL_0-P.PULL+7,2); u=s.solve([(s.i[(y,x)],F/2) for x in(75.,183.)],pin,F*math.tan(math.radians(20)),lip); return -u[3*s.near('R',pin)],abs(u[3*s.i[(y,75.)]+1]-u[3*s.i[(y,183.)]+1])
def stiffness(f=None): f=f or Frame(); return min(10/2/max(f.feed(10,p),1e-9) for p in np.arange(P.GEAR_Y,P.GEAR_Y+STROKE+1,54))
if __name__=='__main__':
    pins=np.arange(P.GEAR_Y,P.GEAR_Y+STROKE+1,27); bad=0; old=Frame(False); new=Frame(); soft=Frame(e=1200.)
    print('left side of the ladder, first foot, against the right side: %.1f N/mm (without the braces %.1f, with softer plastic of 1200 N/mm2 %.1f)'%(stiffness(new),stiffness(old),stiffness(soft))); bad+=stiffness(new)<8
    for F in(25,45,80):
        w=[max(q.pull(F,p,l)[0] for p in pins) for q,l in((old,False),(new,False),(new,True))]; print('pull %2d N: the right rail goes away from the gear by %.1f mm without braces and lip, %.1f with braces, %.2f with both (teeth are 2.85 mm deep in each other; from about 1.0 on less than one pair carries)'%(F,*w))
    bad+=w[2]>.9; print('the teeth of the ladder pull unevenly by %.1f mm at 80 N'%max(new.pull(80,p)[1] for p in pins)); sys.exit(bool(bad))
