"""The real programs with the simulated mechanism: queue (control/x1cqueue), G-code (gcode/change.gcode) and board logic (firmware/changer.py) change plates in the
contact model of plant.py, at the real speeds. The programs see only the seven switches and the printer's status. The person answers what the model shows.
Usage: python cosim.py [case ...]"""
import os, sys, time, math, shutil, tempfile; os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
from multiprocessing import Pool
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../control/tests',H+'/../control']
import plant
from params import *
from swap import tower, block
import world as W, kit
from changer import GRIP, IN, NAMES
from x1cqueue import Halt
class Real(W.World):
    """World with the mechanism replaced by the contact model."""
    def __init__(s,**env):
        s.pl=plant.Plant(fast=1.,**env); s.calm=0; s.trail=[]; super().__init__(blanks=env.get('blanks',2),places=SLOTS); s.Z=100.
        s.cur=0; s.sleep(1)
    def levels(s): k=s.pl.switches(); return [k[n] or bool(s.force.get(NAMES.index(n))) for n in NAMES]
    def tick(s):
        p=s.pl; busy=s.ch.goal is not None or s.todo
        if busy: s.calm=.4
        go=s.calm>0; dt=.005 if go else .05; s.calm-=dt; s.t=round(s.t+dt,6); s.seen=s.t
        L=s.levels() if go or not getattr(s,'L',None) else s.L; s.L=L; rate=s.ch.step(int(s.t*1000),int(s.steps),L)
        if s.ch.motor()!=getattr(s,'mot',None): s.mot=s.ch.motor(); p.motor(s.mot)
        if rate:
            s.steps+=rate*dt; p.target+=rate*dt/113.18*(1 if s.ch.goal==IN else -1)
        y=p.ladder()
        if abs(p.target-y)>2.4: p.target=y+math.copysign(1.0,p.target-y)      # the motor slips: it falls back by a step or two
        if s.todo:
            c=s.todo[0]
            if c[0]=='Z':
                s.Z+=max(-c[2]*dt,min(c[2]*dt,c[1]-s.Z)); p.Z=s.Z
                if s.ch.goal is not None: s.log.append('BAD: bed and ladder move at the same time')
                if s.Z==c[1]: s.todo.pop(0)
            else: s.v['stg_cur']=c[1]; s.todo.pop(0)
        if go: p.tick(round(dt/p.e['dt']))
        s.hook()
def look(w,cur):
    """What an attentive person sees."""
    def f(a):
        p=w.pl; new=p.plate(cur[0]+1) if cur[0]+1<p.n else None; old=p.plate(cur[0])
        if a['kind']=='bare': return old[1]<-250 and abs(old[4])<3 and (new is None or new[1]<-250)
        if a['kind']=='clean': z=bed_z(p.Z)+p.e['z_err']; w.where=(new[0],new[1],new[2]-z,new[3],new[5]-z); return abs(new[2]-z)<.6 and abs(new[5]-z)<.6 and abs(new[3])<.5 and -3<new[1]<.2 and abs(new[0])<2
        return True
    return f
CASE=dict(two_changes=(dict(blanks=2),2),tower_rear=(dict(jobs=[tower],blanks=1),1),block=(dict(jobs=[block],blanks=1),1),row=(dict(jobs=[block],blanks=1,finished=2),1),no_blank=(dict(blanks=0),1),strong_magnet=(dict(p0=5700.,blanks=1),1),magnet_double=(dict(p0=9000.,lam=1.5,jobs=[tower],blanks=1),1))
def run(n):
    t=time.time(); env,k=CASE[n]; d=tempfile.mkdtemp(); o=[]
    try:
        w=Real(**env); q=kit.Store(d+'/q'); w.store=q; q.set(blanks=max(1,env['blanks']),rail=env.get('finished',0)); cur=[0]; w.person=look(w,cur)
        for i in range(k):
            t0=w.t
            try: c=kit.exchange(q,w,w,SLOTS,reach=kit.REACH,see=kit.again(w,q)._see,sleep=w.sleep,clock=w.clock,log=lambda m:None); c.confirm(); o.append('ok, %.0f s, new plate at x %.2f y %.2f z %.2f yaw %.2f rear %.2f'%((w.t-t0,)+w.where)); cur[0]+=1
            except Halt as e: o.append('stopped: %s'%e); break
        o+=[l for l in w.log if 'BAD' in l][:3]
    finally: shutil.rmtree(d,ignore_errors=True)
    return n,o,time.time()-t
EXPECT=dict(no_blank='no new plate',magnet_double='step "out": the ladder did not reach "out": blocked')
if __name__=='__main__':
    a=sys.argv[1:] or list(CASE); bad=0
    with Pool(int(os.environ.get('XLITE_JOBS',3))) as p:
        for n,o,s in p.imap(run,a):
            good=(all(x.startswith('ok') for x in o) if n not in EXPECT else EXPECT[n] in ' '.join(o)) and not any('BAD' in x for x in o); bad+=not good
            print('%-16s %s  (%.0f s)%s'%(n,' | '.join(o),s,'' if good else '   <-- NOT AS EXPECTED'),flush=True)
    print('%d of %d not as expected'%(bad,len(a))); sys.exit(bool(bad))
