"""Read-only concept screen. Run with the supplied venv and -B.
P = PUBLISHED outline and P1P mouth dimensions. A = ASSUMED design values.
K = CALCULATED rigid geometry. S = SIMULATED sampled fit. All lengths mm.
No model of the magnetic field, bending, compliance or X1C interior.
"""
from math import atan, cos, degrees, hypot, sin
from pathlib import Path
import json
import cadquery as cq

outline = json.loads((Path(__file__).resolve().parents[2] /
                       "x1c/reference/plate_outline.json").read_text())
plate = cq.Workplane("XY").polyline([tuple(p) for p in outline]).close().extrude(.65)  # A
b = plate.val().BoundingBox()
print(f"K nominal envelope {b.xlen:.1f} x {b.ylen:.1f}")

def section(x):
    return [y + (x-u)*(v-y)/(w-u)
            for (u,y),(w,v) in zip(outline, outline[1:]+outline[:1])
            if min(u,w) <= x < max(u,w)]

# A fork contact lanes. P outline is asymmetric at the front.
for start in (92, 190):
    front = [min(section(x/10)) for x in range(start*10, (start+32)*10+1)]
    print("K shallowest lip", -max(front))
    assert max(front) <= -9.99

# P intersections with the clear mouth, not with the internals.
left, right = 30.2, 345.2
# A tilted deck and job. y is positive rearwards. Height is above magnet at Z210.
m, nose, tip = .08, 1.4, 232
ang = atan(m)
def height(y):
    return nose + m * (tip-y)

front = 258 - (258+10)*cos(ang)
print(f"K angle {degrees(ang):.3f}, front tab y {front:.3f}, "
      f"h {height(front):.3f}, tail h {height(258):.3f}, "
      f"gap Z211.5 {height(258)+1.5:.3f}, rear tab gap Z216 {height(266)+6:.3f}")
assert height(266)+6 > 3
print(f"K ramp height at Y0 {height(0):.3f}, tilt component {sin(ang):.4f} g")
# A conservative 270 wide bounding box along a straight transfer. Includes
# carriage cheeks. A ±1 degree yaw around plate centre, 3 mm drift.
min_side = float('inf')
for centre in range(187, 200):
    for i in range(-10, 11):
        a = abs(i)*.1*atan(1)/45
        half = 135*cos(a) + 145*sin(a) + 3
        min_side = min(min_side, centre-left-half, right-centre-half)
print(f"S worst side reserve {min_side:.2f}")
assert min_side > 0
# A bed height at Z250 = 11..18 above lip. A 100 part plus 5 motion
# allowance and 1 for sheet. Bounds ignore X1C obstacles below nozzle.
top = height(front) + 100 + 5 + 1
print(f"K top {top:.2f}, to nozzle {210-top:.2f}, "
      f"to assumed upper lip {351-58-top:.2f}, underside to sill >= {11+40}")
assert top < 210
# A outermost tray nose parked 380 beyond front body datum.
pitch, jobs = 290, 5
print("K stroke", 380+tip, "row sweep", (2*jobs-1)*pitch,
      "door reserve for A 350 reach incl. handle", 380-350)
print("K rack force", 1.3*.0980665*.25*6*.55/.008)
print("K wedge push estimate", 12*(m+.2)/(1-m*.2)+12*.2+2)
# P JP cash incl. domestic delivery. A shipping reserve and FX.
servo, leads, adapter, jack = 600, 800, 800, 80
yen = 920+200+600+leads
single = yen+servo+adapter+jack
print("K budgets", [round(4*10.99+20+x/150,2)
                    for x in (yen,single,single+servo+leads)])
