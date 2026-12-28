"""All parts, drawn in the place where they work. Units and frame: params.py. "Left" as seen from the front."""
import math, numpy as np, cadquery as cq
from shapely.geometry import Polygon
from params import *
def bx(x0,x1,y0,y1,z0,z1): return cq.Workplane("XY").box(x1-x0,y1-y0,z1-z0,centered=False).translate((x0,y0,z0))
def cyx(d,y,z,x0,x1): return cq.Workplane("YZ").workplane(offset=x0).center(y,z).circle(d/2).extrude(x1-x0)
def cyy(d,x,z,y0,y1): return cq.Workplane("XZ").workplane(offset=-y0).center(x,z).circle(d/2).extrude(-(y1-y0))
def cyz(d,x,y,z0,z1): return cq.Workplane("XY").workplane(offset=z0).center(x,y).circle(d/2).extrude(z1-z0)
def pyz(p,x0,x1): return cq.Workplane("YZ").workplane(offset=x0).polyline(p).close().extrude(x1-x0)
def pxz(p,y0,y1): return cq.Workplane("XZ").workplane(offset=-y0).polyline(p).close().extrude(-(y1-y0))
def pxy(p,z0,z1): return cq.Workplane("XY").workplane(offset=z0).polyline(p).close().extrude(z1-z0)
def mir(s): return s.mirror("YZ",(MID,0,0))
def add(*q):
    s=q[0]
    for k in q[1:]: s=s.union(k)
    return s
def add_cut(s,q):
    for k in q: s=s.cut(k)
    return s
XO=XW-WALL                      # outer face of the left wall
ROOF=UP+STRIP_B+STRIP_TOP+1.5   # underside of the lip that holds finished strips down
TOP=ROOF+3.0
MID_Z=STRIP_B+STRIP_TOP+.6      # underside of the middle ledge: holds the strip of a blank down while its plate hangs free
# ---- switches: boards of 40 x 16 mm with a lever, bought with their cable ---------------------------------------
SW_L,SW_W,SW_BACK,SW_T,SW_BODY,SW_TIP=40.,16.,2.2,1.6,16.3,4.5
PRESSED=SW_BODY+1.15            # so far a part presses the lever (the lever's stop: 0.7)
def on(plane,s): return cq.Workplane(obj=s.val().moved(cq.Location(plane)))
def B(u0,u1,v0,v1,w0,w1): return cq.Workplane("XY").box(u1-u0,v1-v0,w1-w0,centered=False).translate((u0,v0,w0))
def ref_board(plane,pressed=False,tip=6.6):
    t=SW_BACK+SW_T; s=add(B(0,SW_L,0,SW_W,SW_BACK,t),B(1.3,20.8,6.5,SW_BODY,t,t+6.4),B(26.8,SW_L-1,1,15,t,t+11.9))
    s=s.union(B(1.3,20.8,SW_BODY-.01,SW_BODY+.7,t+1,t+5.4) if pressed else cq.Workplane("XY").workplane(offset=t+1).polyline([(20.3,SW_BODY-.1),(20.3,SW_BODY+.5),(3.3,SW_BODY+tip),(3.0,SW_BODY+tip-.4)]).close().extrude(4.4))
    return on(plane,s)
def pocket(plane,wall=3.0):
    """Tray for one board: floor behind it (4 posts leave room for solder), rim on three sides, slot for a cable tie. Returns (add, cut)."""
    e=2.2; c=.3; h=SW_BACK+SW_T
    a=B(-c-e,SW_L+c+e,-c-e,SW_W+c,-wall,h).cut(B(-c,SW_L+c,-c,SW_W+c+1,0,h+1)).union(B(20.9,26.5,-c-e+.1,SW_W+c,-.1,SW_BACK)).union(B(-c-e+.1,1.0,0,5,-.1,SW_BACK)).union(B(SW_L-3,SW_L+c+e-.1,-c,SW_W,-.1,SW_BACK).cut(B(SW_L-3.1,SW_L-1,2,14,.2,3)))
    return on(plane,a),on(plane,B(21.7,25.7,-20,-c-.01,-wall-1,h+1).intersect(B(21.7,25.7,-c-e-1,-c-.01,-wall-1,h+1)).union(B(21.7,25.7,SW_W+.1,SW_W+c+1,-wall-1,h+1)))
ADJ,ADJ_L=2.5,1.5               # so far the front bar, and the switches of the ladder, can be moved to both sides
BUMP,BUMP_AT=4.0,-115.0         # the ladder's bump: length of its top, and its middle when the ladder is in
SW_AT={'in':BUMP_AT+1.0,'park':BUMP_AT-PARK-1.0,'out':BUMP_AT-STROKE-1.0}      # y of the lever's contact point
def half(s,n):
    """The bump has to meet the free end of each lever first: coming from the hinge it would click somewhere within 9 mm, depending on the ladder's play. Only "in" is reached
    on the way in, so its board and holder are turned by half a turn about the axis of the lever's stroke."""
    return s.rotate((0,SW_AT[n],LEVER_Z),(1,SW_AT[n],LEVER_Z),180) if n=='in' else s
LEVER_Z=15.2; HOLD_Z=-.6        # height of the levers; of the screws of the holders
def plane_ladder(n):
    """Boards of in, park, out: outside of the left wall, lever through a window ("in": before half()). u toward the front of the track (-y), v = +x, w = up."""
    return cq.Plane((XW+.4-PRESSED,SW_AT[n]+SW_TIP,LEVER_Z-7.0),(0,-1,0),(0,0,1))
FRONT_X=(22.0,206.5)            # contact points of the switches left and right
def plane_front(x): return cq.Plane((x-SW_TIP,TAB_Y[1]-Y_BACK+PRESSED,-.6),(1,0,0),(0,0,-1))      # u = +x, v = -y, w = down
def plane_top(y): return cq.Plane((2*MID-XW+4.0,y-SW_TIP,UP+STRIP_B+STRIP_TOP+PRESSED),(0,1,0),(-1,0,0))      # right wall: u = +y, v = down, w = inward
# ---- walls ------------------------------------------------------------------------------------------------------
def taper(y,out,x1,z,up,h=.8,l=7.):
    """Wedge that is cut off the end of a ledge, so that nothing meets a square edge. out: direction from the ledge to its free end. up: +1 upper face."""
    return pyz([(y+out*.1,z+up*.1),(y+out*.1,z-up*h),(y-out*l,z+up*.1)],XW-.1,x1+.1)
def profile(y0,y1,roof=True,middle=True):
    s=add(bx(XO,XW,y0,y1,-BLANKS,TOP),bx(XW-.1,4,y0,y1,-4,0),bx(XW-.1,3,y0,y1,UP-4,UP),bx(XW-.1,3,y0,y1,-BLANKS,-BLANKS+5))
    if middle: s=s.union(bx(XW-.1,-3,y0,y1,MID_Z,9))
    if roof: s=s.union(bx(XW-.1,-1.5,y0,y1,ROOF,TOP))
    for y,o in((y0,-1),(y1,1)):
        s=s.cut(taper(y,o,4,0,1)).cut(taper(y,o,3,UP,1))
        if roof: s=s.cut(taper(y,o,-1.5,ROOF,-1))
        if middle: s=s.cut(taper(y,o,-3,MID_Z,-1)).cut(taper(y,o,-3,9,1,.4))
    return s
J_Y,J_Z=10.0,(-9.0,25.2)       # screws of the outer joint plates
T_Y,T_Z=(8.0,18.0),(-BLANKS+12,-BLANKS+28)     # screws of the ties
def joints(s,y,o):
    """Holes at the end y of a wall; o = +1: the wall lies toward +y of it."""
    for z in J_Z: s=s.cut(cyx(TAP,y+o*J_Y,z,XO-1,XW+1))
    for t in T_Y[:1]:
        for z in T_Z: s=s.cut(cyx(SCREW,y+o*t,z,XO-1,XW+1))
    return s
def windows(s,y0,y1):
    """Holes that only save filament."""
    n=2; a=26.; w=(y1-y0-2*a-(n-1)*16)/n; z0,z1=-BLANKS+20,-14
    for i in range(n): p=y0+a+i*(w+16); s=s.cut(pyz([(p,z0+8),(p+8,z0),(p+w-8,z0),(p+w,z0+8),(p+w,z1-8),(p+w-8,z1),(p+8,z1),(p,z1-8)],XO-1,XW+1))
    return s
def ladder_window(s,n):
    y=SW_AT[n]+SW_TIP      # the plug of the board only needs a pocket: 1.6 mm of wall stays behind it and carries the ledge
    a=ADJ_L+.3    # the board moves with its holder
    for c in(bx(XO-1,XW+1,y-SW_L-a,y+a,10.0,14.2),bx(XO-1,XW+1,y-21-a,y+a,14.1,18.7),bx(XO-1,XW-1.6,y-SW_L-a,y-26.7+a,14.1,24.3),cyx(TAP,y+8,HOLD_Z,XO-1,XW+1),cyx(TAP,y-28,HOLD_Z,XO-1,XW+1)): s=s.cut(half(c,n))
    return s
def wall_span(i):
    k=max(0,i-1-N_BASE); y1=Y_CHEEK-FRONT_L-SEG*(i-1-k)-MORE*k; return y1-(SEG if i<=N_BASE else MORE),y1          # i = 1, 2, ...
def top_window(s,y):
    """Room for the board of exit or full. Drawn on the left, like every wall."""
    return s.cut(bx(XO-1,0,y-SW_TIP-3.5,y-SW_TIP+SW_L+3.5,ROOF-.5,TOP+30)).cut(cyx(TAP,y+1,12.5,XO-1,XO+4)).cut(cyx(TAP,y+31,12.5,XO-1,XO+4))
GEAR_M,PIN_N,BIG_N=1.5,12,48
BIG_W=GEAR_M*(BIG_N/2+1)+2.5      # half of the window for the big wheel
BR_Y=(-68.5,24.0)               # beyond the motor, or no key reaches the heads
GEAR_Y=-385.0; GEAR_X=2*MID-XW-.4-GEAR_M+GEAR_M*PIN_N/2+.15          # axis of the double gear, right side of the machine
def drive_window(s):
    y=GEAR_Y; s=s.cut(bx(XO-1,-2.9,y-13,y+13,5.9,9.1)).cut(bx(XO-1,XW+1,y-13,y+13,-29,17.9)).cut(bx(XO-1,XW+1,y-BIG_W,y+BIG_W,-29,-17)).cut(bx(XO-1,XW+1,y-9.5,y+9.5,-42,-28)).cut(cyz(JD+1.5,2*MID-GEAR_X,y,17,28.5))
    for a in BR_Y:
        for z in BR_Z: s=s.cut(cyx(TAP,y+a,z,XO-1,XW+1))
    for a in(-20,20): s=s.cut(cyx(TAP,y+a,25.2,XO-1,XW+1))
    x=RIB_R[1]+LIP_AIR; l=pxz([(x,17.9),(x,19.5),(x-3.1,22.6),(x+4,22.6),(x+4,17.9)],y-34,y+34)
    for o in(-1,1): l=l.cut(pxy([(x-9,y+o*34.1),(x+1.2,y+o*34.1),(x,y+o*28),(x-3.1,y+o*28),(x-9,y+o*34.1)],0,UP-4))
    return s.union(l)      # the lip behind the rib: the teeth push the rail away from the gear
def wall(i,right=False):
    """Wall i behind the front one, drawn on the left. The right ones are mirrored in the print list."""
    y0,y1=wall_span(i); s=joints(joints(profile(y0,y1),y0,1),y1,-1); drive=right and y0<GEAR_Y<y1
    if not drive: s=windows(s,y0,y1)
    else: s=s.cut(bx(XO-1,XW+1,y0+26,GEAR_Y-78,-BLANKS+20,-14))
    if drive: s=drive_window(s)
    if not right:
        for n in SW_AT:
            if y0<SW_AT[n]-20 and SW_AT[n]<y1: s=ladder_window(s,n)
    if right:
        for y in dict.fromkeys((EXIT_Y,FULL_Y)):
            if y0<y<y1: s=top_window(s,y)
    return s
STOP_IN=3.0                     # so far beyond its place inside the ladder meets a fixed stop, on the right, where the motor pushes it: 7.5 mm beyond, its puller would stand under the bed
FLAG=(3.6,7.0,6.0,21.9)         # the flag on the puller's right lug that meets it: x (drawn on the left), length, top. It passes beside the lip at the drive
PAWL_X,PAWL_Z=XO-4.4,UP-2.5     # axis of the pawl
BUMP_Y=(-56.0,-75.0); BUMP_H=1.0        # raised part of the upper ledge: the rear edge of the last finished plate rests on it, so that the tabs of the next strip, which comes out tilted, push it and do not ride over it
def bump(x1): return pyz([(BUMP_Y[0]+9,UP-.1),(BUMP_Y[0],UP+BUMP_H),(BUMP_Y[1],UP+BUMP_H),(BUMP_Y[1]-9,UP-.1)],XW-.1,x1)
FUN=(-49.0,-121.0); FUN_H=13.0  # the lip above the finished strips: comes down between these two y and presses the tilted plate level, or its hook rises off the ladder
POST=(-3.8,0.0); POST_X=-(BED_SIDE+2.0); POST_Z=UP+38.0      # a post beside the path of the plate: when the last magnets let go, the bent plate jumps inward, and the ends of its strip stop here. Its front also jumps up by 25 mm: over a lower post it came down to one side and turned
POST_PLAN=[(XW,POST[0]),(POST_X,POST[0]),(POST_X,POST[1]-2.8),(POST_X-2.8,POST[1]),(XW,POST[1])]      # seen from above. The slope toward the printer leads the plate's front corner out again when the plate has jumped in and a little to one side: behind a square post it stuck
def front_wall(right=False):
    y0=Y_CHEEK-FRONT_L; h=FUN_H; f,g=FUN
    s=profile(y0,Y_WALL,roof=False).union(bx(XO,XW,y0,Y_WALL,TOP-1,TOP)).union(pyz([(y0,ROOF),(g,ROOF),(f,ROOF+h),(Y_WALL,ROOF+h),(Y_WALL,TOP+h),(f,TOP+h),(g,TOP),(y0,TOP)],XW-.1,-1.5)).union(pyz([(g,TOP-1),(Y_WALL,TOP-1),(Y_WALL,TOP+h),(f,TOP+h),(g,TOP)],XO,XW))
    s=s.cut(taper(y0,-1,-1.5,ROOF,-1)).union(bx(XO,XW,Y_WALL-.1,Y_CHEEK,-27,UP-5.5)).union(bx(XW-.1,4,Y_WALL-8,Y_CHEEK,-4,0)).cut(taper(Y_CHEEK,1,4,0,1,.5,3))
    s=s.union(bx(XO,XW,Y_CHEEK-.1,POST[1],-27,UP-5.5)).union(pyz([(Y_CHEEK+1.0,UP-5.6),(Y_CHEEK+1.0,UP),(POST[0]-3,POST_Z),(POST[1],POST_Z),(POST[1],UP-5.6)],XO,XW)).union(pxy([(XO,POST[0]),(XW,POST[0])]+POST_PLAN[1:]+[(XO,POST[1])],-10,POST_Z))
    s=s.cut(pxy([(XW+.05,Y_WALL+.05),(XW-FLARE[1],Y_WALL+.05),(XW-FLARE[1],Y_WALL),(XW,Y_WALL-FLARE[0]),(XW+.05,Y_WALL-FLARE[0])],UP,ROOF+h))
    s=windows(joints(s.union(bump(3)),y0,1),y0,Y_WALL)
    for y,z in PB: s=s.cut(cyx(TAP,y,z,XO-1,XW+1))              # pawl block
    for y,z in FB: s=s.cut(cyx(SCREW,y-ADJ,z,XO-1,XW+1)).cut(cyx(SCREW,y+ADJ,z,XO-1,XW+1)).cut(bx(XO-1,XW+1,y-ADJ,y+ADJ,z-SCREW/2,z+SCREW/2))           # front bar: slots, to set where a new plate lands
    for y in(-50,-70): s=s.cut(cyx(TAP,y,-BLANKS+16,XO-1,XW+1))        # anchor
    if not right:
        for n in('in','park'): s=ladder_window(s,n)
    else: y=RAIL_0-PULL+FLAG[2]+STOP_IN; s=s.union(pxz([(-1.1,UP-3.9),(3.4,18.0),(7.2,18.0),(7.2,UP-4.5),(3.2,UP-.5),(-1.1,UP-.5)],y,y+9))
    return s
PB=[(-26.0,-9.0),(-15.5,4.0)]; FB=[(-28.0,-20.5),(-16.0,-20.5)]
# ---- pawls ------------------------------------------------------------------------------------------------------
PW=(-23.8,-12.2)                # width of the pawl in y
def pawl():
    s=bx(PAWL_X,12,*PW,UP-5.5,UP+.5).union(cyy(8,PAWL_X,PAWL_Z,*PW)).cut(cyy(SCREW+.2,PAWL_X,PAWL_Z,-40,0))
    return s.cut(pxz([(12.1,UP-5.6),(6,UP-5.6),(12.1,UP-2.5)],-30,-5)).cut(pyz([(PW[0]-.1,UP+.6),(PW[0]-.1,UP-.3),(PW[0]+4,UP+.6)],-9,13)).cut(pyz([(PW[1]+.1,UP+.6),(PW[1]+.1,UP-2.2),(PW[1]-1.2,UP-.8),(PW[1]-4,UP+.6)],-30,13))      # the sheet slides over its inner edge
def pawl_block():
    a=XO-8.8; s=bx(a,XO,-28.6,-7.6,-14,10).union(bx(a,XO-1.5,-28.6,PW[0]-.3,-14,UP+2)).union(bx(a,XO-1.5,PW[1]+.3,-7.6,-14,UP+2))      # 22.8 mm beside the plate: the door opening can be as near as 23
    s=s.cut(cyy(SCREW,PAWL_X,PAWL_Z,-40,-20)).cut(cyy(TAP,PAWL_X,PAWL_Z,-14,0))
    for y,z in PB: s=s.cut(cyx(SCREW,y,z,XO-20,XO+1)).cut(cyx(6.4,y,z,XO-20,XO-5))
    return s
# ---- front bar: stop for the blanks, two switches ------------------------------------------------------------------
STOP_Y=RIB_Y[1]-Y_BACK; BAR_Y=TAB_Y[1]-Y_BACK
def front_bar():
    xr=2*MID-XW; s=add(bx(XW,xr,BAR_Y,Y_CHEEK-.5,-26,-21),bx(XW,-1,BAR_Y,Y_CHEEK-.5,-26,-4.6),bx(xr-8,xr,BAR_Y,Y_CHEEK-.5,-26,-4.6),bx(RIB_X[0]+1,RIB_X[1]-1,STOP_Y,STOP_Y+7,-26,-6.0),bx(XW,xr,BAR_Y,BAR_Y+3,-26,-16.8))
    for x in FRONT_X:
        q=plane_front(x); s=s.union(on(q,add(B(21.2,26.4,-.3,SW_W,SW_BACK+SW_T,21),B(-3,SW_L+3,-2.0,-.3,1.4,21),B(-3,-.3,-2,8,1.4,21),B(SW_L+.3,SW_L+3,-2,SW_W-2,1.4,21)))).cut(on(q,add(B(21.9,25.7,-3,-.3,0,8),B(21.9,25.7,-3,SW_W+3,17.0,19.2))))
        s=s.union(on(q,B(21.2,26.4,-2.0,-.31,17,21)))
    for y,z in FB:
        for a,b in((XW-1,XW+9),(xr-9,xr+1)): s=s.cut(cyx(TAP,y,z,a,b))
    return s
# ---- ties, joint plates, anchor ------------------------------------------------------------------------------------
def tie(y=0.0):
    xr=2*MID-XW; z0,z1=-BLANKS+5.2,-BLANKS+36; s=add(bx(XW,xr,y-4,y+4,z0,z0+18),bx(XW,XW+9,y-13,y+13,z0,z1),bx(xr-9,xr,y-13,y+13,z0,z1))
    for t in(-T_Y[0],T_Y[0]):
        for z in T_Z:
            for a,b in((XW-1,XW+10),(xr-10,xr+1)): s=s.cut(cyx(TAP,y+t,z,a,b))
    return s
def joint_plate(y=0.0):
    s=bx(XO-4,XO,y-16,y+16,J_Z[0]-6,J_Z[1]+5)
    for z in J_Z:
        for t in(-J_Y,J_Y): s=s.cut(cyx(SCREW,y+t,z,XO-5,XO+1))
    return s
PAD=4.0
def ref_printer():
    """Front of the printer as far as it matters: base with sill, both sides of the door opening, the door standing open."""
    b=-BLANKS; a=-JAMB; c=258+JAMB; return add(bx(a-40,c+40,FACE_Y,20,b+PAD+2.5,b+SILL),bx(a-40,a,FACE_Y,20,b+SILL-1,150),bx(c,c+40,FACE_Y,20,b+SILL-1,150),bx(DOOR_X-6,DOOR_X,FACE_Y-320,FACE_Y+.1,b+SILL,150))
def anchor(right=False):
    """Goes under a front foot of the printer: its weight holds the track, a ring keeps the foot in place."""
    x,y=MID-(FOOT_RIGHT if right else FOOT_LEFT),FOOT_Y; r=FOOT_D/2+.5; b=-BLANKS
    s=add(cyz(2*r+8,x,y,b,b+PAD+1.5),bx(min(x-10,XO-22),XO-.3,-84,y,b,b+PAD),bx(XO-4.3,XO-.3,-84,-38,b,b+26)).cut(cyz(2*r,x,y,b+PAD,b+PAD+9))
    for t in(-50,-70): s=s.cut(bx(XO-9,XO+1,t-7.5,t+7.5,b+16-SCREW/2,b+16+SCREW/2))
    return s.union(bx(XO-20,XO-4.2,-84,-80,b,b+20))
def foot_pad():
    r=FOOT_D/2+.5; return cyz(2*r+8,0,0,0,PAD+1.5).cut(cyz(2*r,0,0,PAD,PAD+9))
# ---- ladder -------------------------------------------------------------------------------------------------------
RZ=(9.4,17.2); RX=1.0; RB=XW+.4; RU=-5.4      # rail: height; inner face; outer face below; outer face of its upper half
FOOT_Y0=STRIP_Y[0]-Y_BACK    # pushing face of the first foot when the ladder is in
RAIL_0=PW[0]-1.5                # inner end of the ladder's rails; only the arms with the teeth reach further
RAIL_END=FOOT_Y0-FEET*(SLOTS-1)-31
_e=FOOT_Y0-FEET*(min(SLOTS,3)-1)-31; _n=math.ceil((RAIL_0-_e)/240)
RAILS=[RAIL_0-(RAIL_0-_e)*i/_n for i in range(_n+1)]+[_e-MORE*(i+1) for i in range(2*max(0,SLOTS-3))]; N_RAIL=len(RAILS)-1       # ends of the pieces, from the printer outward
def rail_joints(): return RAILS[1:-1]
LEAD=.8                         # the first foot on the left sits so much further in: that side of the ladder stays behind by about as much when it pushes (sim/frame.py), and springs back if it does not
def feet(): return [FOOT_Y0-FEET*i for i in range(SLOTS)]
RACK=(GEAR_Y-14,GEAR_Y+STROKE+14)      # part of the right rail that has teeth
def rack(y0,y1):
    """Teeth of the right rail, drawn on the left like the rail itself. Tips at RB."""
    m=GEAR_M; p=math.pi*m; t=math.tan(math.radians(20)); xp=RB+m; o=[]; k0=math.floor((y0-GEAR_Y)/p); q=[(RB+2.35*m+.6,y0),(RB+2.35*m,y0)]
    for k in range(k0,math.ceil((y1-GEAR_Y)/p)+1):
        c=GEAR_Y+k*p; a=p/4
        for y,x in((c-a-1.25*m*t,xp+1.25*m),(c-a+m*t,xp-m),(c+a-m*t,xp-m),(c+a+1.25*m*t,xp+1.25*m)):
            if y0<y<y1: q.append((x,y))
    return pxy(q+[(RB+2.35*m,y1),(RB+2.35*m+.6,y1)],*RZ)
LUG=17.0                        # a tie of the ladder holds the rail this far to both sides of a joint
def lug_screws(n,a,b):
    q=[(a+4.5,11.8),(a+12.0,15.2),(b-12.0,15.2),(b-4.5,11.8)]; return dict(puller=q[:2]+q[3:],rung=q,rung_end=q[::3])[n]
PULL=42.0                       # length of the puller's lugs
def ladder_ties():
    """(name, y0, y1 of its lugs)."""
    return [('puller',RAIL_0-PULL,RAIL_0)]+[('rung',y-LUG,y+LUG) for y in rail_joints()]+[('rung_end',RAIL_END,RAIL_END+2*LUG-13)]
BRACE_W,BRACE_L,BRACE_Z=16.0,22.0,13.3     # diagonal braces of the ladder: width, length of a lug, height of its screws
def braces():
    """(y on the left rail, y on the right rail) of each brace, middle of the lugs. The motor drives the right rail only: without them the left one stays behind by some mm (sim/frame.py).
    They lean to both sides in turn, so some are always pulled."""
    T=ladder_ties(); swing=[(y-FT[0]-15,y-FT[0]+15) for y in feet()]; o=[]
    for (n,a,b),(m,c,d) in list(zip(T,T[1:]))[:3]:
        hi,lo=a-1.5-BRACE_L/2,d+1.5+BRACE_L/2
        for p,q in swing:
            if p<lo+BRACE_L/2 and lo-BRACE_L/2<q: lo=q+BRACE_L/2
        o.append((hi,lo))
    return [((l,h) if i%2==0 else (h,l)) for i,(h,l) in enumerate(o)]
def brace(i):
    yl,yr=braces()[i]; far=2*MID; d=math.hypot(far-8,yr-yl); a=math.degrees(math.atan2(yr-yl,far-8)); s=add_cut(bx(-3,d+3,-BRACE_W/2,BRACE_W/2,RUNG_Z,L_TOP),slant(-BRACE_W/2,BRACE_W/2,RUNG_Z,x1=400)).rotate((0,0,0),(0,0,1),a).translate((4,yl,0)).intersect(bx(RX+.1,far-RX-.1,-9999,9999,0,99))
    for y,m in((yl,0),(yr,1)):
        l=bx(RX+.1,RX+6,y-BRACE_L/2,y+BRACE_L/2,RUNG_Z,RZ[1])
        for t in BRACE_S: l=l.cut(cyx(SCREW,y+t,BRACE_Z,0,9))
        s=s.union(mir(l) if m else l)
    return s
BRACE_S=(-6.5,6.5)
LIP_AIR=.4                      # air between the rib on the right rail and the lip that keeps it at the gear
HOLD=(-47.0,-112.0,22.4)        # rib on both rails under the upper ledge of the front walls (22.5): from, to, top
RIB_R=(-4.9,-1.5)               # the rib: x, drawn on the left like the rail
def rail(i,right=False):
    y1,y0=RAILS[i:i+2]; s=bx(RB,RX,y0,y1,RZ[0],12.8).union(bx(RU,RX,y0,y1,12.7,RZ[1]))
    if right:
        a,b=max(y0,RACK[0]),min(y1,RACK[1])
        if b-a>5:
            s=s.cut(bx(RB-1,RU+.01,a,b,0,30)).union(rack(a,b)); r=pxz([(RIB_R[0],RZ[1]-.1),(RIB_R[1],RZ[1]-.1),(RIB_R[1],19.3),(RIB_R[1]-2.5,21.8),(RIB_R[0],21.8)],a,b)
            for y,o in((RACK[0],1),(RACK[1],-1)): r=r.cut(pxy([(RIB_R[1]+.1,y-o),(RIB_R[1]+.1,y+o*6),(RIB_R[1]-1.2,y-o)],0,99))      # finds its way behind the lip
            s=s.union(r)
    elif i==0: y=BUMP_AT; s=s.union(pxy([(RU+.1,y-BUMP/2-4),(RB,y-BUMP/2),(RB,y+BUMP/2),(RU+.1,y+BUMP/2+4)],12.7,RZ[1]))
    if i==0: s=s.cut(pyz([(RAIL_0+.1,RZ[0]-.1),(RAIL_0+.1,RZ[0]+1),(RAIL_0-5,RZ[0]-.1)],RB-1,RX+1))
    if i==0:      # holds the inner end of the ladder down when a new blank hangs into the printer and tips its strip up
        r=pxz([(RIB_R[0],RZ[1]-.1),(RIB_R[1],RZ[1]-.1),*([(RIB_R[1],19.3),(RIB_R[1]+19.3-HOLD[2],HOLD[2])] if right else [(RIB_R[1],HOLD[2])]),(RIB_R[0],HOLD[2])],HOLD[1],HOLD[0])      # on the right it has to pass behind the lip
        for y,o in((HOLD[0],1),(HOLD[1],-1)): r=r.cut(pyz([(y+o,RZ[1]),(y+o,99),(y-o*12,99),(y-o*12,HOLD[2]),(y,RZ[1]+1)],-9,9))
        s=s.union(r)
    for y in feet()[:1]: s=s.cut(cyx(TAP,y-FT[0]+(0 if right else LEAD),FT[2],RB+1,RX+1)) if i==0 else s
    for y in feet()[1:]:
        if y0<y-3<=y1: s=s.union(bx(RX-.1,7.6,y-FT[1]-3.5,y-FT[1],RZ[0],FT[2]-.3)).cut(cyx(TAP,y-FT[0],FT[2],RB+1,RX+1)).cut(cyx(SCREW,y-FT[0],FT[2],RX,9))
    for n,a,b in dict.fromkeys(ladder_ties()+[t for e in(FOOT_Y0-FEET*(k-1)-31 for k in range(3,SLOTS+1)) for t in(('rung',e-LUG,e+LUG),('rung_end',e,e+2*LUG-13))]):      # the last rail has the holes for a rung too: there the ladder can be made longer
        for y,z in lug_screws(n,a,b):
            if y0<y<y1: s=s.cut(cyx(TAP,y,z,RB+1.5,RX+1))
    for q in braces():
        for t in BRACE_S:
            if y0<q[right]+t<y1: s=s.cut(cyx(TAP,q[right]+t,BRACE_Z,RB+1.5,RX+1))
    return s
FOOT_IN=6.0                     # the first foot hangs on the puller's lug, so much further in than the others on the rail
FOOT_B=2.0                      # its lowest point
FT=(3.6,4.4,13.4)               # foot: pivot behind its pushing face; thickness; height of the pivot
def foot(y=None):
    y=FOOT_Y0 if y is None else y; a,t,z=FT; d=FOOT_IN if y==FOOT_Y0 else 0
    s=add(cyx(7.6,y-a,z,1.4,7.4),pyz([(y-t+.0,z),(y-t+.2,FOOT_B),(y-.6,FOOT_B),(y,FOOT_B+.6),(y,z-1),(y-a+3.4,z)],1.4,7.4)).cut(cyx(SCREW+.2,y-a,z,0,9))
    return s.cut(bx(0,9,y-t-9,y-t,RZ[0]-9,RZ[1])).translate((d,0,0))
PULL_Z=STRIP_B+STRIP_TOP+.8     # (5.8) underside of the puller: it also keeps the strip of a blank down on the ledges until the blank lies on the bed
L_TOP=10.2                      # top of all bars of the ladder. They lie low, because the tabs of the finished plates hang over them
def crossbar(y0,y1,z0=None,z1=L_TOP): z0=RUNG_Z if z0 is None else z0; return bx(RX+.1,2*MID-RX-.1,y0,y1,z0,z1)
def slant(y0,y1,z,d=1.0,x1=300): return [pyz([(q-o,z+d+1),(q+o*(d+1),z-1),(q-o,z-1)],-9,x1) for q,o in((y0,1),(y1,-1))]      # cuts the lower edges of a bar: should it ever touch a strip, it slides over it
def lugs(a,b,sc,z0=None):
    z0=RUNG_Z if z0 is None else z0
    s=bx(RX+.1,RX+6,a,b,z0,RZ[1])
    for y,z in sc: s=s.cut(cyx(SCREW,y,z,0,9))
    return s.union(mir(s))
def seats(s,sc):
    """Room for the screw heads in a crossbar."""
    for y,z in sc: q=cyx(HEAD,y,z,RX+5.9,RX+10); s=s.cut(q).cut(mir(q))
    return s
def rung(y=0.0): return add_cut(crossbar(y-5,y+5),slant(y-5,y+5,RUNG_Z)).union(lugs(y-LUG,y+LUG,lug_screws('rung',y-LUG,y+LUG)))
def rung_end():
    a=RAIL_END; b=a+2*LUG-13; sc=lug_screws('rung_end',a,b); return seats(add_cut(crossbar(a+4,a+14),slant(a+4,a+14,RUNG_Z)).union(lugs(a,b,sc)),sc)
TEETH=(66.0,90.0),(168.0,192.0)      # wide: a tilted plate hangs on the tip of one of them, across the layers. The rib reaches from 62 to 196
TIP_Y=TOOTH_Y-4.3              # tip of the teeth: 3 mm behind the hook rib of a plate that comes down
TOOTH=[(TOOTH_Y,9),(TOOTH_Y,UP-RIB),(TIP_Y,UP-1.5),(TIP_Y+2,UP-1.5),(TOOTH_Y+4.0,UP-6.5),(TOOTH_Y+4.0,9)]      # leans over the hook rib by 20 degrees: a plate that jumps when it comes off is caught under it, and the pull draws the plate down
def puller():
    a,b=RAIL_0-PULL,RAIL_0; y=FOOT_Y0; k=bx(RX+5.9,RX+12.6,y-FT[1]-4,y-FT[1],PULL_Z,FT[2]-.3)      # k: the first foot's stop
    sc=lug_screws('puller',a,b); s=seats(crossbar(a,a+14,PULL_Z).union(lugs(a,b,sc,PULL_Z)),sc).union(k.translate((0,LEAD,0))).union(mir(k))
    for x0,x1 in TEETH: s=s.union(bx(x0-3,x1+3,a+13,TOOTH_Y+4.0,PULL_Z,12.2))      # arms: the cross bar runs behind the feet, which need the room before it
    f=cyx(SCREW,y-FT[0],FT[2],0,14); s=s.cut(f.translate((0,LEAD,0))).cut(mir(f))
    for q,o in((a,1),(b,-1)): s=s.cut(pyz([(q-o,PULL_Z-1),(q-o,PULL_Z+2.2),(q+3*o,PULL_Z-1)],-9,300))      # lead in over the strips
    for x0,x1 in TEETH: s=s.union(pyz(TOOTH,x0,x1))
    return s.union(mir(bx(FLAG[0],FLAG[1],a,a+FLAG[2],RZ[1]-.1,FLAG[3])))
# ---- strip on every plate --------------------------------------------------------------------------------------------
GLUE=.5                         # depth of the pocket
GLUE_X=(LIP[0]+3,LIP_OPEN-4)    # from where to where
def strip():
    """z = 0 here is the plate's underside."""
    y0,y1=STRIP_Y; b,t=-STRIP_B,STRIP_TOP
    s=pyz([(y0+.8,t),(y0,t-.8),(y0,b+.8),(y0+.8,b),(y1-.8,b),(y1,b+.8),(y1,t)],-EAR,258+EAR)
    s=s.union(pyz([(RIB_Y[1]-RIB_CUT,t-2),(RIB_Y[1]-RIB_CUT,b),(RIB_Y[1],b-RIB),(RIB_Y[0],b-RIB),(RIB_Y[0]-RIB,b),(RIB_Y[0]-RIB,t-2)],*RIB_X))      # slopes 45 degrees, so it prints without support
    for x in FRONT_X: s=s.union(bx(x+TAB_X[0],x+TAB_X[1],*TAB_Y,b-TAB,t-2))
    s=s.union(bx(LIP[0],LIP[1],y1-.1,y1+LIP_OUT-3,b,-.1)).cut(bx(*GLUE_X,y1+.8,y1+LIP_OUT-4.2,-.1-GLUE,0))      # the tongue under the lip, with a pocket for 0.6 mm of silicone (sim/glue.py: a stiff glue would bend the plate when it gets warm)
    for x in np.arange(GLUE_X[0]+7,GLUE_X[1]-5,12.0): s=s.cut(cyz(3.6,x,y1+3.3,b-1,0)).cut(cq.Workplane('XY').workplane(offset=b-.1).center(x,y1+3.3).circle(3.2).workplane(offset=1.5).circle(1.8).loft())      # the silicone comes through these holes and sets in their wide ends like the heads of rivets: it holds, also if it does not stick well to PETG
    return s
def ref_plate():
    e=PLATE_L-LIP_OUT; b=e-8      # rear edge of tab and body
    s=bx(0,258,0,b,0,PLATE_T).edges("|Z").fillet(7).union(pxy([(74,.1),(84,-LIP_OUT),(250,-LIP_OUT),(258,-2.5),(258,8),(74,8)],0,PLATE_T)).union(bx(93,165,b-1,e,0,PLATE_T))
    if LIP_OPEN<LIP[1]: a=LIP_OPEN; s=s.cut(pxy([(a,-7),(a+14,-7),(a+7.5,0),(a,0)],-1,2)).cut(pxy([(a+18,-7),(a+25,-7),(a+25,0),(a+11.5,0)],-1,2))
    return s.cut(bx(107,151,b,b+2,-1,2))
# ---- drive -----------------------------------------------------------------------------------------------------------
def involute(n,m,z0,z1,play=.1,ad=1.0,root=1.25):
    r=n*m/2; rb=r*math.cos(math.radians(20)); ra=r+ad*m; rf=r-root*m; inv=lambda R: math.tan(math.acos(min(1,rb/R)))-math.acos(min(1,rb/R)); half=math.pi/2/n-play/2/r; o=[]
    for k in range(n):
        c=2*math.pi*k/n; R=np.linspace(max(rb,rf),ra,7); a=[half+inv(r)-inv(q) for q in R]
        o+=[(rf,c-a[0]-.24/n)]+[(q,c-w) for q,w in zip(R,a)]+[(q,c+w) for q,w in zip(R[::-1],a[::-1])]+[(rf,c+a[0]+.24/n)]
    return pxy([(q*math.cos(w),q*math.sin(w)) for q,w in o],z0,z1)
GZ=(-27.0,-19.0); JD=8.0        # big wheel's height; axle of the double gear
MOTOR=(2*MID-XO+27.5,None)
_dx=MOTOR[0]-GEAR_X; _d=GEAR_M*(BIG_N+PIN_N)/2+.2; MOTOR=(MOTOR[0],GEAR_Y-math.sqrt(_d*_d-_dx*_dx)); MOTOR_Z=GZ[0]-5.6       # face of the motor
AXLE=(MOTOR_Z-6.0,27.5)
def gear():
    """Double gear, printed standing on its big wheel; turns on the axle."""
    return add(involute(BIG_N,GEAR_M,*GZ),cyz(13,0,0,GZ[1]-.1,9.4),cq.Workplane('XY').workplane(offset=6.1).circle(6.5).workplane(offset=3.2).circle(10.2).loft(),involute(PIN_N,GEAR_M,9.29,17.4)).cut(cyz(JD+.4,0,0,GZ[0]-1,18))
def axle():
    """Printed lying on its flat."""
    return cyz(JD,GEAR_X,GEAR_Y,AXLE[0]+.3,AXLE[1]-.3).cut(bx(GEAR_X+JD/2-.8,GEAR_X+9,GEAR_Y-9,GEAR_Y+9,-99,99))
def motor_pinion():
    s=involute(PIN_N,GEAR_M,GZ[0]-.4,GZ[1]+5); b=cyz(MOTOR_SHAFT+.15,0,0,-99,99).cut(bx(MOTOR_SHAFT/2-.4,9,-9,9,-99,99)); return s.cut(b)
MOTOR_AT=((-15.5,-15.5),(15.5,-15.5),(15.5,15.5))      # three screws: over the fourth the big wheel turns, without room for a head
BR_Z=(-43.0,-58.0)              # screws of the bracket
def drive_bracket():
    """Shelf for the motor, printed upside down: the motor hangs under it."""
    x0=2*MID-XO; y0,y1=GEAR_Y-73,GEAR_Y+32; mx,my=MOTOR; z=MOTOR_Z; e=mx+22; s=add(bx(x0,x0+5,y0,y1,z-32,z+5),bx(x0,e,GEAR_Y-64,GEAR_Y+13,z,z+5),cyz(12.6,GEAR_X,GEAR_Y,AXLE[0]-2,z+5))
    for a in(GEAR_Y-64,GEAR_Y+9): s=s.union(pxz([(x0,z+.1),(e,z+.1),(e,z-4),(x0+5,z-30),(x0,z-30)],a,a+4))
    s=s.cut(cyz(23,mx,my,z-1,z+6)).cut(cyz(JD+.2,GEAR_X,GEAR_Y,AXLE[0],0))
    for a,b in MOTOR_AT: s=s.cut(cyz(SCREW,mx+a,my+b,z-1,z+6))
    for a in BR_Y:
        for q in BR_Z: s=s.cut(cyx(SCREW,GEAR_Y+a,q,x0-1,x0+9))
    return s
def gear_cap():
    # shorter toward the printer: there the holder of the switch "exit" begins, and it moves with the measured LIP_OUT
    x0=2*MID-XO; y=GEAR_Y; s=bx(x0,x0+4,y-26,y+23,18.0,TOP).union(bx(x0,GEAR_X+9,y-9,y+9,18.0,AXLE[1]+2)).cut(cyz(JD+.2,GEAR_X,y,10,AXLE[1]))
    for a in(-20,20): s=s.cut(cyx(SCREW,y+a,25.2,x0-1,x0+9))
    return s
def ref_motor():
    mx,my=MOTOR; return bx(mx-21.2,mx+21.2,my-21.2,my+21.2,MOTOR_Z-40,MOTOR_Z).union(cyz(22,mx,my,MOTOR_Z-.1,MOTOR_Z+2)).union(cyz(MOTOR_SHAFT,mx,my,MOTOR_Z,MOTOR_Z+22))
# ---- holders of the switches on the walls --------------------------------------------------------------------------------
def holder_ladder(n='in'):
    p=plane_ladder(n); a,c=pocket(p); y=SW_AT[n]+SW_TIP; keep=bx(XO-40,XO,-9999,9999,-99,99)
    s=a.intersect(keep).union(bx(XO-4,XO,y-33,y+13,HOLD_Z-5,5.5)).cut(c)
    for t in(8,-28): s=s.cut(cyx(SCREW,y+t-ADJ_L,HOLD_Z,XO-9,XO+1)).cut(cyx(SCREW,y+t+ADJ_L,HOLD_Z,XO-9,XO+1)).cut(bx(XO-9,XO+1,y+t-ADJ_L,y+t+ADJ_L,HOLD_Z-SCREW/2,HOLD_Z+SCREW/2))
    return half(s,n)
def holder_top(yc=None):
    yc=EXIT_Y if yc is None else yc; p=plane_top(yc); a,c=pocket(p,5.0); x0=2*MID-XO
    s=a.cut(bx(0,x0,-9999,9999,-99,TOP-3)).union(bx(x0,x0+4,yc-SW_TIP-2.5,yc-SW_TIP+SW_L+2.5,7,TOP+16)).cut(c)
    for t in(1,31): s=s.cut(cyx(SCREW,yc+t,12.5,x0-1,x0+9).union(bx(x0-1,x0+9,yc+t-SCREW/2,yc+t+SCREW/2,11,14)))
    return s
def box():
    """Open tray for the UNO with its shield; a cable tie holds it."""
    return bx(0,86,0,68,0,24).cut(bx(2.4,83.6,2.4,65.6,2.4,30)).cut(bx(-1,3,10,58,4,30)).cut(bx(10,76,-1,70,14,30)).cut(bx(38,42,14,17,-1,4)).cut(bx(38,42,51,54,-1,4))
# ---- screws ---------------------------------------------------------------------------------------------------------------
HEAD=6.4
def screws():
    """All M3 screws of BUILD: (what they hold, where: s = track, l = ladder, underside of the head, direction, length)."""
    o=[]; far=2*MID
    def on_x(n,g,x,y,z,L,sides=(0,1),inward=1):
        for r in sides: o.append((n+(' right' if r else ' left'),g,(far-x if r else x,y,z),(-inward if r else inward,0,0),L))
    for i in range(1,N_WALLS+1):
        e=wall_span(i)[1]
        for z in J_Z:
            for t in(-J_Y,J_Y): on_x('joint plate %d'%i,'s',XO-4,e+t,z,8)
        for z in T_Z:
            for t in(-T_Y[0],T_Y[0]): on_x('tie %d'%i,'s',XO,e+t,z,12)
    for z in T_Z: on_x('tie outer end','s',XO,wall_span(N_WALLS)[0]+T_Y[0],z,12)
    for y,z in FB: on_x('front bar','s',XO,y,z,12)
    for y,z in PB: on_x('pawl block','s',XO-5,y,z,10)
    for r in(0,1): o.append(('pawl axle '+('right' if r else 'left'),'s',(far-PAWL_X if r else PAWL_X,-28.6,PAWL_Z),(0,1,0),20))
    for y in(-50,-70): on_x('anchor','s',XO-4.3,y,-BLANKS+16,8)
    for n in SW_AT:
        for t in(8,-28): on_x('holder '+n,'s',XO-4,SW_AT[n]+(1,-1)[n=='in']*(SW_TIP+t),2*LEVER_Z-HOLD_Z if n=='in' else HOLD_Z,8,(0,))
    for n,y in dict(exit=EXIT_Y,full=FULL_Y).items():
        for t in(1,31): on_x('holder '+n,'s',XO-4,y+t,12.5,8,(1,))
    for a in BR_Y:
        for z in BR_Z: on_x('drive bracket','s',XO-5,GEAR_Y+a,z,12,(1,))
    for a in(-20,20): on_x('gear cap','s',XO-4,GEAR_Y+a,25.2,8,(1,))
    for a,c in MOTOR_AT: o.append(('motor','s',(MOTOR[0]+a,MOTOR[1]+c,MOTOR_Z+5),(0,0,-1),8))
    for n,a,c in ladder_ties():
        for y,z in lug_screws(n,a,c): on_x('%s at %.0f'%(n,a),'l',RX+6,y,z,12,inward=-1)
    for i,q in enumerate(braces()):
        for r in(0,1):
            for t in BRACE_S: on_x('brace %d'%i,'l',RX+6,q[r]+t,BRACE_Z,12,(r,),-1)
    for i,y in enumerate(feet()):
        for r in(0,1): on_x('foot %d'%i,'l',7.4+(0 if i else FOOT_IN),y-FT[0]+(0 if i or r else LEAD),FT[2],12 if i else 16,(r,),-1)
    return o
# ---- what to print ----------------------------------------------------------------------------------------------------
def print_list():
    """name: (function, how many, how it is turned for the printer, settings)."""
    L=[('y',-90)]; R=[('y',90)]; D=('z',45); w='3 walls, 20 % infill'; f='4 walls, 40 % infill'; t='4 walls, 15 % infill'
    o={'strip':(strip,SLOTS+2,[('x',90),D],t+', brim 5 mm. One of them is for MEASURE C and the first silicone'),'front_wall_left':(front_wall,1,L,w),'front_wall_right':(lambda:mir(front_wall(True)),1,R,w)}
    for side in(0,1):
        kinds={}
        for i in range(1,N_WALLS+1):
            y0,y1=wall_span(i); k=(('short',) if i>N_BASE else ())+tuple(n for n in(SW_AT if not side else ()) if y0<SW_AT[n]-20 and SW_AT[n]<y1)+tuple(n for n,y in(('drive',GEAR_Y),('exit',EXIT_Y),('full',FULL_Y)) if side and y0<y<y1); kinds.setdefault(k,[]).append(i)
        for k,i in kinds.items(): o['wall_%s_%s'%(('left','right')[side],'_'.join(k) or 'plain')]=((lambda i=i[0]:mir(wall(i,True))) if side else (lambda i=i[0]:wall(i)),len(i),(L,R)[side],w)
    o.update({'joint_plate':(joint_plate,2*N_WALLS,L,w),'tie':(tie,N_WALLS+1,[D],w),'front_bar':(front_bar,1,[D],w),'pawl_left':(pawl,1,[('x',90)],f),'pawl_right':(lambda:mir(pawl()),1,[('x',90)],f),'pawl_block_left':(pawl_block,1,L,f),'pawl_block_right':(lambda:mir(pawl_block()),1,R,f),
        'anchor':(anchor,1,[],w),'anchor_right':(lambda:mir(anchor(True)),1,[],w),'foot_pad':(foot_pad,2,[],w),
        'puller':(puller,1,[D],f),'rung_end':(rung_end,1,[D],f),'foot':(lambda:foot(FOOT_Y0),2*SLOTS,L,f)})
    for i,q in enumerate(braces()): o['brace_%d'%(i+1)]=(lambda i=i:brace(i),1,[('z',-45-math.degrees(math.atan2(q[1]-q[0],2*MID-8)))],f)
    if N_RAIL>1: o['rung']=(rung,N_RAIL-1,[D],f)
    b=N_RAIL-2*max(0,SLOTS-3)
    for i in range(min(N_RAIL,b+2)): n=max(1,SLOTS-3) if i>=b else 1; o['rail_left_%d'%(i+1)]=(lambda i=i:rail(i),n,[],f); o['rail_right_%d'%(i+1)]=(lambda i=i:mir(rail(i,True)),n,[],f)
    o.update({'gear':(gear,1,[],f),'axle':(axle,1,[('y',90)],'4 walls, 100 % infill'),'motor_pinion':(motor_pinion,1,[],'4 walls, 100 % infill'),'drive_bracket':(drive_bracket,1,[('x',180)],f),'gear_cap':(gear_cap,1,L,f),
        'switch_holder_track':(lambda:holder_ladder('out'),3,R,w),'switch_holder_top':(lambda:holder_top(EXIT_Y),2,R,w),'box':(box,1,[],w)}); return o
PRINT=print_list()
