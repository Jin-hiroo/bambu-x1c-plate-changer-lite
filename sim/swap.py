"""Whole plate changes in the contact model, with the steps and proofs of docs/DESIGN.md. Usage: python swap.py [case ...]; without names all cases, 4 at a time."""
import os, sys, time; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
from multiprocessing import Pool
import plant
from plant import *
def change(p,cur,new,say=None):
    """One change. cur: number of the finished plate, new: number of the blank. Returns (reason for a stop or None, measurements)."""
    o={}; L=lambda *a: say and print('   ',*a,flush=True); sw=p.switches
    def need(on='',off=''):
        k=sw(); return [n for n in on.split() if not k[n]]+['not '+n for n in off.split() if k[n]]
    if (w:=need('park','in out left right full')): return 'rest: %s'%w,o
    p.bed(Z_CLEAR,20); p.fmax=0
    if not p.go(0) or (w:=need('in','park left right')): return 'hook: %s'%(w or 'blocked'),o
    p.bed(Z_HOOK); p.hook(); o['hooked']=round(p.ladder(),1); p.motor()      # it holds the ladder from here on (HOLDS in the board's program)
    if (w:=need('','left right park')): return 'hook: %s'%w,o
    p.bed(Z_LOW); p.motor(); o['crept']=round(p.ladder(),1); had=[k for k,v in sw().items() if v]; q=p.plate(cur); o['peeled']=[round(x,1) for x in q]; L('peeled',o['peeled'])
    if (w:=need('','left right')): return 'peel: %s'%w,o
    p.fmax=0; f=p.e['fast']; p.e['fast']=1.; ok=p.go(-45); p.e['fast']=f; ok=ok and p.go(-STROKE+40); opened=not sw()['exit'] or 'exit' not in had; ok=ok and p.go(-STROKE); o['pull']=round(p.fmax,1); o['finished']=[round(x,1) for x in p.plate(cur)]; L('out',ok,o['finished'],'force',o['pull'])
    if not ok or not opened or (w:=need('out exit','left right')): return 'out: %s'%('blocked at %.0f'%p.ladder() if not ok else 'exit never opened' if not opened else w),o
    if (p.e['finished']+cur+1>=SLOTS)!=sw()['full']: return 'full does not tell the truth',o
    p.bed(Z_CLEAR,20); p.bed(Z_LOW,20)
    if (w:=need('out','left right')): return 'low: %s'%w,o
    p.fmax=0; ok=p.go(0); o['push']=round(p.fmax,1); q=p.plate(new); o['hover']=[round(x,2) for x in q]; o['rear over bed']=round(q[5]-bed_z(Z_LOW)-p.e['z_err'],1); L('fed',ok,o['hover'],'rear over bed',o['rear over bed'],'force',o['push'])
    if not ok or (w:=need('in left right')): return 'feed: %s'%(w or 'blocked at %.0f'%p.ladder()),o
    p.bed(Z_LAY); L('laid',[round(x,2) for x in p.plate(new)])
    if (w:=need('in left right')): return 'lay: %s'%w,o
    p.go(-PARK)
    if (w:=need('park left right','in')): return 'park: %s'%w,o
    p.bed(Z_HOLD_,10); p.run(.2); o['pawls']=[round(a,1) for a in p.pawls()]
    if (w:=need('park','left right')): return 'up: %s'%w,o
    q=p.plate(new); q=[q[0]-0,q[1],q[2]-bed_z(Z_HOLD_)-p.e['z_err'],q[3],q[4],q[5]-bed_z(Z_HOLD_)-p.e['z_err']]; o['on bed']=[round(x,2) for x in q]; L('on bed: x %.2f y %.2f z %.2f yaw %.2f pitch %.2f rear z %.2f'%tuple(q),'pawls',o['pawls'])
    if max(o['pawls'])>2: return 'a pawl did not fall back',o
    if abs(q[2])>.6 or abs(q[5])>.6: return 'plate does not lie flat',o
    if not -2.6<q[1]<.2 or abs(q[0])>2: return 'plate lies in the wrong place',o
    return None,o
# Speeds: the real ones (gcode/change.gcode, firmware) are 5 and 10 mm/s for the bed, 25 and 8 for the ladder. Here the first 45 mm of the way out, where the last magnets let go, run at real speed,
# everything else 3 times (bed: up to 6 times) as fast, to save time.
# At 12 times the speed the plate slides on the bed when the magnets are strong: an error of the time step, gone with half the step or half the speed
Z_HOLD_=100.
tower=(60,60,150,129,210,.4); block=(240,240,20,129,129,.6); heavy=(200,200,40,129,129,.6); tall=(80,80,150,129,129,.4); small=(40,40,40,40,60,.05); side=(60,200,60,220,129,.6)
CASE=dict(
 plain={},two_changes=dict(blanks=2,changes=2),three_changes=dict(blanks=3,changes=3),heavy=dict(jobs=[heavy]),tall=dict(jobs=[tall]),row_bare=dict(blanks=1,finished=1,jobs=[None]),row_mixed=dict(blanks=1,finished=2,jobs=[block,tall,small]),small_part=dict(jobs=[small]),stiff_rear=dict(jobs=[(100,100,40,129,190,.25)]),wide_rear=dict(jobs=[(200,60,40,129,200,.3)]),tower_mid=dict(jobs=[(60,60,150,129,180,.4)]),low_rear=dict(jobs=[(60,60,30,129,180,.1)]),bare=dict(jobs=[None]),tower_rear=dict(jobs=[tower]),block=dict(jobs=[block]),too_heavy=dict(jobs=[(240,240,20,129,129,1.0)]),magnet_extreme=dict(jobs=[None],p0=6000.,lam=1.5),magnet_double=dict(jobs=[tower],p0=9000.,lam=1.5),one_side=dict(jobs=[side]),
 rough=dict(mu=.4,mu_bed=.45),smooth=dict(mu=.12,mu_bed=.15),strong_magnet=dict(p0=5700.),strong_magnet_bare=dict(p0=5700.,jobs=[None]),weak_magnet=dict(p0=2500.,lam=.7),
 blanks_left=dict(dx=-.9),blanks_right=dict(dx=.9),blanks_turned=dict(yaw=.35),blanks_turned_back=dict(yaw=-.35),blanks_far=dict(row=3.),blanks_near=dict(row=-2.),
 bed_high=dict(z_err=1.5),bed_low=dict(z_err=-1.5),pawl_sticky=dict(pawl_fric=2e-4),full_row=dict(blanks=1,finished=2),loose_ledges=dict(play=.5),soft_ladder=dict(rack=3.),stiff_ladder=dict(rack=20.),heavy_sheet=dict(sheet=.38),thin_sheet=dict(t=.4))
LIMIT=('magnet_double',)       # magnets more than twice as strong and with 1.5 times the reach, print at the rear: the motor slips, nothing breaks
def run(n,say=False):
    t=time.time(); c=dict(CASE[n]); k=c.pop('changes',1); 
    try:
        plant.pieces(c.pop('pieces',9)); p=Plant(**c); r=[]
        for i in range(k):
            why,o=change(p,i,i+1,say); r.append((why,o))
            if why: break
    except Exception as e: r=[('model failed: %r'%e,{})]
    return n,r,time.time()-t
def main():
    a=[x for x in sys.argv[1:]]; bad=0; t=time.time()
    if a and '/' in a[0]: i,n=map(int,a[0].split('/')); a=list(CASE)[i-1::n]      # '1/2': the first half of all cases
    if len(a)==1: n,r,s=run(a[0],True); print(n,r,'%.0f s'%s); return bool(r[-1][0])
    with Pool(int(os.environ.get('XLITE_JOBS',4))) as p:
        for n,r,s in p.imap(run,a or list(CASE)):
            for why,o in r: print('%-20s %-34s %s  (%.0f s)'%(n,why or 'ok',' '.join('%s %s'%(k,' '.join('%g'%x for x in(v if isinstance(v,list) else [v]))) for k,v in o.items() if k not in('peeled','finished')),s),flush=True); bad+=bool(why)!=(n in LIMIT)
    print('%d of %d cases not as expected (%s: beyond the limit, has to stop), %.0f s'%(bad,len(a or CASE),', '.join(LIMIT),time.time()-t)); return bool(bad)
if __name__=='__main__': sys.exit(main())
