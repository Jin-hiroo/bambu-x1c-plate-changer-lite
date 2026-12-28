"""Do the parts still fit when the printer measures differently? Draws everything again with other sizes (XLITE_TRY) and other numbers of places, and runs check.py.
Usage: python spread.py          writes out/spread.md. One variation takes about 3 minutes, so they run two at a time."""
import os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
TRY=['BED_250=60','BED_250=72','FACE_Y=0','FACE_Y=-18','SILL=56','JAMB=23,FACE_Y=-20','DOOR_X=-31','FOOT_Y=15,FOOT_D=36','FOOT_LEFT=150,FOOT_RIGHT=157','LIP_OUT=9','LIP_OUT=9,BED_FRONT=0.9','LIP_OUT=10.3','LIP_OUT=11.5','LIP_OUT=13','LIP_OUT=12,PLATE_L=278','PLATE_L=274','PLATE_L=278','BED_250=62,LIP_OUT=11,PLATE_L=277','BED_250=68,LIP_OUT=9.5,PLATE_L=275','PLATE_T=0.8','PLATE_T=0.5','Z_LOW=240','BED_SIDE=2.5,BED_FRONT=2','BED_250=61,SILL=54,JAMB=24,FACE_Y=-14','SLOTS=2','SLOTS=4','SLOTS=5','SLOTS=6','SLOTS=6,PLATE_L=275','SLOTS=6,PLATE_L=274','SLOTS=5,PLATE_L=274','SLOTS=6,PLATE_L=278','SLOTS=7','LIP_OUT=9,BED_FRONT=2.5']
def one(t):
    e=dict(os.environ,XLITE_JOBS='2'); e.update({'XLITE_SLOTS':t[6],'XLITE_TRY':t[8:]} if t.startswith('SLOTS') else {'XLITE_TRY':t}); r=subprocess.run([sys.executable,'check.py'],cwd=H,env=e,capture_output=True,text=True,encoding='utf8',errors='replace'); n=subprocess.run([sys.executable,'params.py'],cwd=H,env=e,capture_output=True,text=True)
    c=[l.strip() for l in r.stdout.splitlines() if 'mm3 at' in l]; return t,(c or (['check.py failed: '+r.stderr.strip()[-200:]] if r.returncode and not c else []))+[l for l in n.stdout.splitlines() if 'NO GO' in l]
if __name__=='__main__':
    t0=time.time(); a=sys.argv[1:] or TRY; o=['# Other sizes','','| Tried | Result |','|---|---|']
    with ThreadPoolExecutor(int(os.environ.get('XLITE_JOBS',2))) as p:
        for t,c in p.map(one,a): print(t,c or 'ok',flush=True); o.append('| %s | %s |'%(t.replace(',',', ').replace('=',' = '),'; '.join(c) or 'fits'))
    if not sys.argv[1:]: open(H+'/out/spread.md','w',encoding='utf8',newline='\n').write('\n'.join(o)+'\n')
    print('%.0f s'%(time.time()-t0))
