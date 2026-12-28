"""How hard is it to draw a plate out of the printer? Flexible plate (1D beam across its whole width) over the magnetic bed.
The plate's front lies on fixed supports at rail height, the bed stands D mm lower. S = how far the plate has been drawn out.
CALCULATED. Inputs that nobody has published: magnet pull p0 and how fast it fades with distance (lam), friction mu.
p0: 3.4 kPa mean, 5.7 kPa best spot, from one owner's washer test (COMMUNITY, x1c/reference/facts.md). Heights w: 0 = rail level."""
import numpy as np, sys
B,E=258.,200e3; DOOR=-27.; G=9.81
PARTS={'bare':None,'thin sheet 200x200x2':(29,229,200,2,.10),'part 100x100x50':(79,179,100,50,.30),'plate-size block 240x240x20':(9,249,240,20,1.0),'tower 60x60x150 at rear':(180,240,60,150,.40)}
def solve(S,D,part,p0=5.7,lam=1.,t=.5,ear=2.0,h=3.,mug=None):
    y=np.arange(-26.,266.+h/2,h); Y=y-S; n=len(y)                       # y on the plate, Y in the printer
    EI=np.full(n,E*B*t**3/12); wt=np.full(n,.27*G/n); 
    if part: a,b,w_,th,kg=part; m=(y>=a)&(y<=b); EI[m]+=2300*w_*th**3/12; wt[m]+=kg*G/m.sum()
    DD=(np.eye(n,k=-1)-2*np.eye(n)+np.eye(n,k=1))[1:-1]/h**2; K=DD.T@(EI[1:-1,None]*DD)*h
    bed=(Y>=0)&(Y<=258)&(y>=0)&(y<=258); rail=(Y<=DOOR)|((y<=-12)&(Y<=-12)); eart=(y<=-12)
    kc=60*B*h; ks=2000.; c=p0*1e-3*B*h*bed
    top=ear+np.clip((Y-(DOOR-100))/100,0,1)*12                              # hold-down over the ears of the clip, wide at the door
    def parts(w):
        g=w+D; gp=np.maximum(g,0); mag=c*np.exp(-gp/lam)
        fb=np.where(bed,kc*np.maximum(-g,0),0); fr=np.where(rail,ks*np.maximum(-w,0),0); fe=np.where(eart,ks*np.maximum(w-top,0),0)
        return mag,fb,fr,fe,g
    def en(w):
        mag,fb,fr,fe,g=parts(w)
        return .5*w@K@w+wt@w+(c*lam*(1-np.exp(-np.maximum(g,0)/lam))).sum()+(fb**2).sum()/2/kc+((fr**2).sum()+(fe**2).sum())/2/ks
    def gr(w): mag,fb,fr,fe,g=parts(w); return K@w+wt+mag-fb-fr+fe
    w=np.where(Y<0,0.,-D*np.clip(Y/60,0,1)) if D else np.zeros(n)
    w=np.minimum(w,0); lm=1e-3; e=en(w)
    for it in range(1500):
        r=gr(w)
        if abs(r).max()<2e-3: break
        mag,fb,fr,fe,g=parts(w); H=K+np.diag(np.where(fb>0,kc,0)+np.where(fr>0,ks,0)+np.where(fe>0,ks,0)-np.where(g>=0,mag/lam,0))
        d=np.linalg.solve(H+lm*np.eye(n),-r); d*=min(1,3/abs(d).max()); ev=en(w+d)
        if d@r<0 and ev<=e+1e-9: w,e,lm=w+d,ev,max(lm/4,1e-9)
        else: lm=max(lm*5,1e-6)
    mag,fb,fr,fe,g=parts(w); return dict(bed=fb.sum(),rail=fr.sum(),ear=fe.sum(),front=w[0],rear=w[-1],it=it)
if __name__=='__main__':
    print('pull = 0.3*(bed+rail+ear), N;  front/rear = height of the edges against the rail')
    for name,p in PARTS.items():
        print('\n'+name); print('   S\\D '+''.join(f'{d:>22}' for d in(2,5,10,20,35,50)))
        for S in(0,30,60,100,140,180,210):
            L=[]
            for D in(2,5,10,20,35,50):
                r=solve(S,D,p); L.append(f"{.3*(r['bed']+r['rail']+r['ear']):5.0f} (e{r['ear']:4.0f},r{r['rear']:5.0f}){'!' if r['it']>1490 else ' '}")
            print(f'{S:5d}  '+' '.join(L),flush=True)
