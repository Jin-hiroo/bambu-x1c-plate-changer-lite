"""Pictures of the assembly (out/img). Usage: python render.py [picture ...]"""
import os, sys, pickle, numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
import check as C, parts as P
from params import *
OUT=os.path.dirname(os.path.abspath(__file__))+'/out/img'
COL=dict(wall=(.93,.91,.86),o=(.91,.44,.23),lad=(.25,.52,.60),ref=(.55,.58,.62),plate=(.43,.42,.37),blank=(.80,.70,.36),el=(.13,.35,.65),bed=(.29,.27,.25),job=(.35,.62,.38))
def poly(ms):
    a=vtk.vtkAppendPolyData()
    for v,t in ms:
        p=vtk.vtkPolyData(); q=vtk.vtkPoints(); q.SetData(numpy_to_vtk(np.asarray(v,float),deep=1)); c=vtk.vtkCellArray(); T=np.hstack([np.full((len(t),1),3),np.asarray(t)]).ravel().astype(np.int64); c.SetCells(len(t),numpy_to_vtkIdTypeArray(T,deep=1)); p.SetPoints(q); p.SetPolys(c); a.AddInputData(p)
    n=vtk.vtkPolyDataNormals(); n.SetInputConnection(a.GetOutputPort()); n.SetFeatureAngle(30); n.SplittingOn(); n.Update(); return n.GetOutput()
RAW={}
def raw(k):
    if k not in RAW:
        t=C.twin(k); m=pickle.load(open(C.file(t or k),'rb')); RAW[k]=[(v*(-1,1,1)+(2*MID,0,0) if t else v,f[:,::-1] if t else f) for v,f in m]
    return RAW[k]
def box(x0,x1,y0,y1,z0,z1): return C.mesh(P.bx(x0,x1,y0,y1,z0,z1))
def scene(ladder=0.,bed=None,blanks=(),finished=(),onbed=None,printer=True,pawl=0,hide=()):
    """ladder: 0 in, -STROKE out. blanks, finished: how far each strip stands in front of the printer. bed: G-code Z. onbed: height of a job on it, or None."""
    S=[]
    for k,(f,g) in C.SH.items():
        if g in('plate','free') or any(h in k for h in hide) or k=='printer' and not printer: continue
        c='ref' if k=='printer' else 'el' if k.startswith('switch') or k=='motor' else 'o' if 'pawl' in k and 'block' not in k or 'gear'==k or 'foot' in k or 'pinion' in k else 'lad' if g=='l' else 'wall'
        m=raw(k)
        if g in('l','foot'): m=[(v+(0,ladder,0),t) for v,t in m]
        if g=='pawl' and pawl:
            s=-1 if 'left' in k else 1; w=np.radians(pawl*s); x0=P.PAWL_X if s<0 else 2*MID-P.PAWL_X; R=np.array([[np.cos(w),0,np.sin(w)],[0,1,0],[-np.sin(w),0,np.cos(w)]]); o=np.array((x0,0,P.PAWL_Z)); m=[((v-o)@R.T+o,t) for v,t in m]
        S.append((m,c,.35 if k=='printer' else 1.))
    pl=raw('plate')
    def plate(y,z,job=None):
        S.append(([(v+(0,y,z),t) for v,t in pl[:]],'blank' if job is None else 'plate',1.))
        if job: a,b,h=job; S.append((box(129-a/2,129+a/2,y+129-b/2,y+129+b/2,z+PLATE_T,z+PLATE_T+h),'job',1.))
    if bed is not None: z=bed_z(bed); S.append((box(1,257,2,258,z-9,z),'bed',1.))
    if onbed is not None: plate(-Y_BACK,bed_z(bed),onbed or None)
    for y in blanks: plate(-Y_BACK-y,STRIP_B+.02)
    for y,j in finished: plate(-Y_BACK-y,UP+STRIP_B+.02,j)
    return S
def shot(file,S,eye,at,zoom=1.,size=(1600,900),up=(0,0,1),near=None):
    R=vtk.vtkRenderer(); R.SetBackground(1,1,1); W=vtk.vtkRenderWindow(); W.SetOffScreenRendering(1); W.SetMultiSamples(8); W.SetSize(*size); W.AddRenderer(R)
    for m,c,op in S:
        mp=vtk.vtkPolyDataMapper(); mp.SetInputData(poly(m)); mp.ScalarVisibilityOff()
        if near is not None:
            p=vtk.vtkPlane(); p.SetOrigin(*near[0]); p.SetNormal(*near[1]); mp.AddClippingPlane(p)
        a=vtk.vtkActor(); a.SetMapper(mp); q=a.GetProperty(); q.SetColor(*COL[c]); q.SetOpacity(op); q.SetAmbient(.25); q.SetDiffuse(.75); q.SetSpecular(.1); R.AddActor(a)
    l=vtk.vtkLightKit(); l.AddLightsToRenderer(R); cam=R.GetActiveCamera(); cam.SetPosition(*eye); cam.SetFocalPoint(*at); cam.SetViewUp(*up); cam.SetViewAngle(30/zoom); R.ResetCameraClippingRange(); W.Render()
    f=vtk.vtkWindowToImageFilter(); f.SetInput(W); f.ReadFrontBufferOff(); w=vtk.vtkPNGWriter(); w.SetFileName(OUT+'/'+file+'.png'); w.SetInputConnection(f.GetOutputPort()); w.Write(); print(file)
J=[(80,70,45),(100,90,30),(60,60,80),(120,60,50)]
PIC=dict(
 overview=lambda n:shot(n,scene(-PARK,100,[300*i for i in range(1,SLOTS)],[(306+300*(SLOTS-2),J[1])],J[0]),(-950,-1350,900),(110,-330,20),1.05),
 side_peel=lambda n:shot(n,scene(0,Z_LOW,[301.6],[(0,J[0])],hide=('wall left','holder','switch in','switch park','switch out','joint','anchor left')),(-1500,-520,260),(0,-130,0),2.2),
 mechanism=lambda n:shot(n,scene(-90,None,[301],(),printer=False),(-330,-560,430),(110,-150,-10),1.4),
 drive=lambda n:shot(n,scene(-90,None,(),(),printer=False),(720,-760,260),(285,-370,-15),2.6),
 door=lambda n:shot(n,scene(-PARK,100,(),(),(80,70,45)),(-260,-330,190),(30,-20,0),1.7),
 ladder=lambda n:shot(n,scene(0,None,(),(),printer=False,hide=[k for k,(f,g) in C.SH.items() if g not in('l','foot')]),(-560,-1000,820),(118,-350,0),1.2),
 below=lambda n:shot(n,scene(-20,None,(),(),printer=False),(-200,-500,-420),(129,-120,0),1.4))
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); C.load()
    for n in sys.argv[1:] or PIC: PIC[n](n)
