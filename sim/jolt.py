"""How often does the hook lose the plate, or the plate catch somewhere, when the last magnets let go? Random weights, places of the print (also off the middle), frictions, magnets and speeds; the ladder pulls at real speed.
A print on the very rear of the plate is the worst case: it keeps the rear stiff, so all of it lets go at once.
Usage: python jolt.py [trials or from-to [kind,kind]]     kinds: tower (rear), mid, wide, bare, block, stiff (100 mm, off the middle, rear half: with low posts every fifth of them got stuck)"""
import os, sys, math, random
from multiprocessing import Pool
from swap import *
HOLDS=not os.environ.get('XLITE_LOOSE')      # XLITE_LOOSE=1: as it was before, the motor without current while the bed goes down
def one(a):
    kind,seed=a; r=random.Random(seed); q=random.Random(1000+seed); plant.pieces(9)
    x=r.uniform(80,178); j={'tower':(60,60,150,x,r.uniform(200,218),r.uniform(.25,.5)),'mid':(60,60,150,x,r.uniform(150,200),r.uniform(.2,.5)),'wide':(200,60,40,129,r.uniform(190,215),r.uniform(.2,.4)),'bare':None,'block':block,'stiff':(q.uniform(80,130),q.uniform(80,110),40,q.uniform(110,148),q.uniform(180,200),q.uniform(.15,.4))}[kind]
    p=Plant(blanks=1,jobs=[j],mu=r.uniform(.2,.35),mu_bed=r.uniform(.2,.4),p0=r.uniform(3500,5200)); v=r.uniform(20,28)
    p.go(0); p.bed(Z_HOOK); p.hook(); p.motor(HOLDS); p.bed(Z_LOW); p.motor(); p.e['fast']=1.; dt=p.e['dt']; p.fmax=0; n=slips=0
    while p.target>-75:
        p.target-=v*dt; p.tick(); n+=1
        if abs(p.target-p.ladder())>2.4: p.target=p.ladder()-1; slips+=1        # the motor slips
        if slips>30: return kind,'%d: blocked at %.0f'%(seed,p.ladder()),p.fmax
        if n%40==0 and p.plate(0)[1]-p.ladder()>HOOK+7: return kind,'%d: lost at %.0f'%(seed,p.ladder()),p.fmax      # the ladder has gone on alone. While it is carried along, a tilted plate leans up to HOOK+1.5 behind it; one that is lost stays behind for good
    return kind,None,p.fmax
if __name__=='__main__':
    n=(sys.argv[1:] or ['60'])[0].split('-'); S=range(int(n[0]),int(n[1])) if n[1:] else range(int(n[0])); n=len(S); k=(sys.argv[2:] or ['tower,mid,wide,bare,block,stiff'])[0].split(','); bad=0
    with Pool(int(os.environ.get('XLITE_JOBS',3))) as p: o=p.map(one,[(a,s) for a in k for s in S],chunksize=1)
    for a in k: q=[x for x in o if x[0]==a]; l=[x[1] for x in q if x[1] is not None]; bad+=len(l); print('%-6s lost or blocked %d of %d %s, highest pull %.0f N'%(a,len(l),n,l or '',max(x[2] for x in q)))
    sys.exit(bool(bad))
