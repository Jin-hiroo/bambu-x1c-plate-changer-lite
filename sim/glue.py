"""The strip under the plate's lip is PETG and grows about five times as much as steel. Does the front of the plate stay flat when the bed is hot?
Two layers with an elastic glue between them (shear lag), held down by the magnets under the first 20 mm of the plate. CALCULATED; which temperature the strip reaches is ASSUMED.
Usage: python glue.py"""
import os, sys, math; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cad'))
import types; sys.modules.setdefault('cadquery',types.ModuleType('cadquery'))
from params import *
DA=5e-5                                             # difference of growth per degree, PETG and steel
AP=(STRIP_Y[1]-STRIP_Y[0])*(STRIP_B+STRIP_TOP); IP=AP*(STRIP_B+STRIP_TOP)**2/12; AS=(LIP_OUT+10)*.5; ES=200e3; ARM=(STRIP_B-STRIP_TOP)/2+PLATE_T/2      # strip; steel that goes with it; from the middle of the strip to the middle of the sheet
HALF=(LIP_OPEN-LIP[0]-7)/2; END=(274)/2; B=LIP_OUT-3-2
def bow(warm,G,t,E=1700.,p=4000.):
    """Glue with shear stiffness G (N/mm2) and thickness t. Returns: moment that bends the front edge (held flat), moment the magnets can hold, rise of the ends if nothing held it."""
    k=G*B/t; f=lambda c:1-math.tanh(HALF*math.sqrt(k*c))/(HALF*math.sqrt(k*c)); flat=1/(E*AP)+1/(ES*AS); free=flat+ARM**2/(E*IP); e=DA*(warm-20)
    return e/flat*f(flat)*ARM,p*1e-6*20*HALF**2/2,e/free*f(free)*ARM/(E*IP)*END**2/2
if __name__=='__main__':
    bad=0
    for n,G,t in(('epoxy',800.,.1),('silicone 0.3 mm',.5,.3),('silicone 0.6 mm',.5,.6)):
        for w in(45,60,80):
            m,h,r=bow(w,G,t); print('%-16s strip %d C: bends with %4.0f Nmm, the magnets hold %4.0f Nmm%s; without magnets the ends would rise by %.1f mm'%(n,w,m,h,'' if m<h else ': NOT FLAT',r)); bad+=n=='silicone 0.6 mm' and m*1.5>h
    for F in(25,80,100):      # the pull at the hook rib tilts the strip: the tongue goes down and pulls at the silicone. If nothing holds the strip's underside, all of it
        print('pull %3d N: shear %.2f N/mm2; tension at the tip of the tongue %.2f N/mm2 if the strip hangs free, next to nothing while it lies on a ledge or on the edge of a table'%(F,F/(2*HALF*B),F*(STRIP_B+RIB-.5)/(2*HALF*(B+.8)**2/3)))
    for g in(285,380): m=g*9.81e-3*PLATE_L/2; print('a sheet of %d g that hangs out level from its strip: %3.0f Nmm at the joint; tension at the front edge of the lip %.2f N/mm2'%(g,m,m/(2*HALF*(B+.8)**2/3)))
    sys.exit(bool(bad))
