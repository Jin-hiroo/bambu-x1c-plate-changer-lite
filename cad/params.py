"""Every number you may have to change after measuring your own printer. Millimetres.
Frame of the drawing: x, y as in the slicer (plate body 0 to 258, its front edge y = 0, front lip to y = -10, rear tab to 266; negative y = in front of
the printer). z = 0 is the level of the LOWER ledges (blanks); the table lies BLANKS below it. Printer heights are given as the G-code Z."""
import os, math
# ---- measure these (docs/MEASURE.md, A) --------------------------------------------------------------------------
BED_250   = 65.0    # table to the top of a bare plate's underside (= the bed's surface) with the bed at Z250, printer standing on the four foot pads
FACE_Y    = -6.0    # front face of the printer's base, seen from the plate's front edge (y = 0). Expected 0 to -20
SILL      = 50.0    # table to the top of the door's sill, printer standing on the four foot pads (P1P frame drawing 43.6, feet about 2.5, pads 4)
JAMB      = 30.0    # free width beside the plate, from its edge to the side of the door opening, the smaller of both sides (expected 23 right, 34 left)
DOOR_X    = -34.0   # inner face of the glass door when it stands open at 90 degrees
FOOT_LEFT = 153.0               # from the middle of the plate to the middle of the printer's left front foot
FOOT_RIGHT = 153.0              # the same to the right one
FOOT_Y    = 25.0                # the same, y
FOOT_D    = 30.0                # their diameter
LIP       = (84.0, 250.0)       # straight part of the plate's front lip
LIP_OPEN  = 224.0               # from here to the right the lip has openings (two on Bambu's own plate): no silicone from 4 mm before. No openings: 250
LIP_OUT   = 10.0                # how far the lip stands out from the plate's body
PLATE_T   = 0.65                # plate with its coating
PLATE_L   = 276.0               # front lip to rear tab
MARK_X    = (72.0, 118.0)       # part of the lip where the printer reads its marker: nothing may lie above it
BED_SIDE  = 0.0                 # bed and bed frame stand out this far beside the plate's body, at the front corners
BED_FRONT = 0.0                 # the same, in front of it
HEAD_FREE = 1.5                 # free height under the print head, 8 to 11 mm in front of the nozzle, when the nozzle touches the plate
Z_LOW     = 245.0               # lowest bed position used. 5 mm less than the lowest one your bed reaches without touching anything
DOOR_TOP  = 400.0               # table to the upper edge of the door opening, or to whatever hangs lowest between bed and door, printer on its pads
Y_BACK    = 0.8                 # a new plate is laid down this far in front of the bed's rear tabs
for _q in filter(None, os.environ.get('XLITE_TRY', '').split(',')):      # only for spread.py: other sizes, tried without changing this file
    _k, _v = _q.split('='); assert _k in globals(), _k; globals()[_k] = float(_v)
# ---- how many plates ---------------------------------------------------------------------------------------------
SLOTS     = int(os.environ.get('XLITE_SLOTS', 3))      # places on the track = blanks at the start = finished plates at the end. 3 -> 4 jobs, 4 -> 5 jobs
# ---- bought parts ------------------------------------------------------------------------------------------------
SW_CLICK  = 1.8                 # height above its body at which the lever of your lowest clicking switch clicks
MOTOR_SHAFT = 5.0               # NEMA17 with a flat on its shaft
# ---- design ------------------------------------------------------------------------------------------------------
HOVER     = 30.0                # a blank's front floats this far over the bed until it stands in its place (its rear sags, see sim/swap.py)
STRIP_B, STRIP_TOP = 4.35, PLATE_T                  # the strip: this far below and above the plate's underside
BLANKS    = BED_250+(250-Z_LOW)+HOVER-STRIP_B       # table to z = 0
bed_z     = lambda Z: BED_250+(250-Z)-BLANKS        # surface of the bed in the drawing, for a G-code Z
z_of      = lambda z: 250-(z+BLANKS-BED_250)        # and back
UP        = 26.5                # level of the upper ledges (finished plates)
STROKE    = 324.0               # way of the ladder
FEET      = STROKE-9            # distance of its feet, and of the blanks. 9 mm less, because the tip of a raised foot runs 6 mm ahead of its pushing face
PARK      = 56.0                # way back of the ladder before the bed goes up
NEAR      = 1.0                 # so far from its place inside the ladder may stand when a strip comes down beside its teeth (check.py, "peel")
TRACK     = .5                  # so far the track may stand off its place in front of the printer (docs/BUILD.md 7: 39.5 to 40.5 mm from post to strip)
EAR       = 8.0                 # the strip stands out this far beside the plate
STRIP_Y   = (-LIP_OUT-30.0, -LIP_OUT)       # the strip in front of the lip
RIB       = 13.4                # hook rib and tabs hang this far below it
RIB_Y     = (-LIP_OUT-9.0, -LIP_OUT-7.0)    # hook rib: the lower edge of its inner face takes the pull
LEAN      = math.tan(math.radians(30))      # hook rib (the teeth of the ladder: 20 degrees) leans over: the plate tilts by up to 24 degrees while it is pulled, and it jumps when the last magnets let go
RIB_CUT   = RIB*LEAN
RIB_X     = (62.0, 196.0)       # between the two switches
TAB_Y     = (STRIP_Y[0], STRIP_Y[0]+3.5)    # two tabs at the outer edge: they press the switches left and right, and push the finished plate in front of them
TAB_X     = (-3.5, 5.0)         # so far they reach to both sides of the switches' contact points: the left one has to pass beside the screw head of the first foot
TAB       = 16.1                # so far they hang below the strip
PLATE_ALL = PLATE_L-LIP_OUT-STRIP_Y[0]     # plate with its strip
FINISHED  = PLATE_ALL           # pitch of the finished plates: they push each other
Z_CLEAR   = z_of(UP+RIB+6-STRIP_B+2)            # the hooks of a strip on the bed are 1.6 mm above the teeth of the ladder
Z_PAWL    = z_of(UP+STRIP_B)                    # strip touches the pawls
Z_HOOK    = Z_PAWL+12                           # the strip lies on the pawls: now the ladder goes out by HOOK and takes hold of it
HOOK      = 8.0                                 # so far, or until it feels the rib
Z_LAY     = z_of(STRIP_B-1.0)
Z_FILE    = Z_PAWL-RIB-2                        # nothing below this height in a print file
WALL      = 5.0
XW        = -EAR-1.0            # inner face of the left wall; the right one is its mirror picture
MID       = 129.0
TOOTH_Y   = RIB_Y[1]-Y_BACK+7.3 # front face of the ladder's teeth at the height of the rib's edge, when the ladder is in: 7.3 behind the rib, because the plate creeps inward while it is peeled, and because the tips (4.3 further out) have to pass behind the rib of a plate that lies on its stops, with everything set as badly as docs/ allow (check.py, "peel")
OUT_Y     = TOOTH_Y-STROKE-(RIB_Y[1]-STRIP_Y[0])  # outer face of the finished strip when the ladder is out
track_end = lambda n: min(OUT_Y-FINISHED*(n-1),STRIP_Y[0]-Y_BACK-FEET*n)-4
TRACK_END = track_end(SLOTS)      # the track has to reach at least this far
SEG       = 248.0               # length of one wall
Y_CHEEK   = -12.0               # inner end of the front walls
Y_WALL    = -47.0               # from here outward the walls have their full height: 6 mm in front of a strip on the bed, which passes here up and down
FLARE     = (14.0, 3.5)         # the walls open toward the printer: over so much of their length by so much to each side. A plate that turns while it comes off finds its way in
FRONT_L   = 238.0
MORE      = FEET/2              # each place beyond the third: two more pieces of this length for every wall and every rail. Everything printed before stays
N_BASE    = max(1, math.ceil((Y_CHEEK-FRONT_L-track_end(min(SLOTS,3)))/SEG))
N_WALLS   = N_BASE+2*max(0,SLOTS-3)         # walls behind the front one, on each side
WALLS_END = -(Y_CHEEK-FRONT_L-SEG*N_BASE-MORE*(N_WALLS-N_BASE))      # where the last wall really ends
EXIT_Y    = OUT_Y+6.5                           # switch "exit"
FULL_Y    = EXIT_Y-(FINISHED-8)*(SLOTS-1)       # switch "full": in the row the strips slide over the rear tabs, up to the bodies of the plates: 8 mm less
JOINTS    = [Y_CHEEK-FRONT_L-SEG*min(i,N_BASE)-MORE*max(0,i-N_BASE) for i in range(N_WALLS)]      # where two walls meet
FULL_AIR  = min(max(j-16-(FULL_Y+39),FULL_Y-8-(j+16)) for j in JOINTS)      # from the holder of "full" and its window (8 mm outward to 39 inward) to the next joint plate (16 to both sides)
def marks(k):
    """From where to where the outer face of the strip of blank k may stand when the ladder is parked. The last one has no foot behind it yet: one has to swing down behind it at the end of the way out, also after a way that was half a millimetre short (check.py, "feet"). And further in, a long plate's rear edge would lie under the pair of feet before."""
    a=Y_BACK-STRIP_Y[0]+FEET*k; return (a-2,a+PARK-6) if k<SLOTS else (a-3+max(0,PLATE_L-276),a+STROKE-FEET-7)
RUNG_Z    = STRIP_B+STRIP_TOP+1.8    # (6.8) underside of rungs and braces. The ladder lies on its ledge 0.4 mm lower than drawn, bars hang through by up to 0.5 mm (more after months), and the strips of the waiting blanks reach up to .6 higher than drawn (5.6) when they tilt
GAP_POST  = LIP_OUT+30.0                        # printer's side of the posts to the outer face of a strip that lies on its stops (docs/BUILD.md 7)
GAP_TEETH = (LIP_OUT-4.7, LIP_OUT-3.5)          # ladder at "in": the back of its teeth so far outside of the posts' line. 3.9 less than LIP_OUT by the drawing (docs/TEST_PLAN.md 2b)
AT_STOP   = LIP_OUT-6.55                        # the same when "in" has failed and the ladder has run against its stop (2c)
SCREW, TAP = 3.4, 2.7           # M3 clear hole, M3 hole to cut its own thread
if __name__=='__main__':        # python params.py: what has to stand in config.json and in the end code
    h=dict(hold=100,clear=math.floor(Z_CLEAR),file=math.floor(Z_FILE),hang=round(Z_HOOK),lay=round(Z_LAY),low=math.floor(Z_LOW))
    print('config.json:  "heights": {%s}, "places": %d'%(', '.join('"%s": %d'%x for x in h.items()),SLOTS))
    print('gcode/end_x1c_lite.gcode:  %d three times, %d once.  Prints up to %d mm need no end code of ours'%(h['file'],h['file']-2,h['file']-100))
    top=min(160,math.floor((DOOR_TOP-(BLANKS+UP+STRIP_B)-13)/5)*5,math.floor((h['file']-10.1)/5)*5); print('config.json:  "max_height": %d   (the door leaves %.0f mm above a finished plate; 10 for its jump and 3 to spare are taken off; and it has to stay under %d - 10, or our end code no longer works)'%(top,DOOR_TOP-(BLANKS+UP+STRIP_B),h['file']))
    print('marks on the outside of the right walls for the outer face of each blank\'s strip, ladder parked, mm from the OUTER end of the track (a printed track is some mm shorter than drawn, and the ladder with it):')
    for k in range(1,SLOTS+1): lo,hi=marks(k); print('   blank %d: %.0f to %.0f   (by the drawing %.0f to %.0f from the inner end)%s'%(k,max(0,WALLS_END-hi),WALLS_END-lo,lo,hi,'' if k<SLOTS else ', no foot behind it'))
    print('strip touches the pawls at Z%.1f, a blank leaves the lower ledges at Z%.1f. Lower ledges %.1f mm above the table, upper ones %.1f'%(Z_PAWL,Z_LAY-1,BLANKS,BLANKS+UP))
    print('for the set-up in front of the printer: first look at Z%d (the bed stands %.0f mm above the two posts), then at Z%d (strip and walls at the same height)'%(h['clear']-25,bed_z(h['clear']-25)-UP-38,h['clear']))
    print('BUILD 7, posts to strip: %.1f mm, %.1f to %.1f on both sides'%(GAP_POST,GAP_POST-TRACK,GAP_POST+TRACK))
    print('TEST_PLAN 2b, back of the teeth to the line of the posts, ladder at "in": %.1f to %.1f mm (%.1f by the drawing), measured %.0f to %.0f mm above the table'%(*GAP_TEETH,LIP_OUT-3.9,BLANKS+10,BLANKS+19))
    print('TEST_PLAN 2c, the same with the ladder against its stop: at least %.1f mm'%(AT_STOP-.45))
    print('for the early test with one wall: the undersides of the rungs %.0f mm above the table, the wall standing on it'%(BLANKS+RUNG_Z))
    print('the track reaches %.0f mm in front of the plate, the ladder %.0f'%(WALLS_END,STROKE+FEET*(SLOTS-1)-STRIP_Y[0]+Y_BACK+31))      # RAIL_END in parts.py
    for ok,t in((h['hold']+30<h['file'],'the bed has to stand higher than the pawls at the end of a print'),(BLANKS+STRIP_B-17-SILL>5,'the rear edge of a blank, which hangs down by up to 17 mm, has to pass above the door sill: SILL is too high'),(BED_SIDE<=2.5,'the bed stands out so far at the sides that no room is left for the posts beside the plate: BED_SIDE'),(BED_FRONT<=2.5,'the bed stands out under the front lip, where the strip has to sit: BED_FRONT'),(AT_STOP-BED_FRONT-TRACK>=.5,'if the switch "in" ever fails, the ladder meets the bed before its stop: LIP_OUT is too small, or BED_FRONT too large, for this design'),(9<=LIP_OUT<=13,'no lip shorter than 9 or longer than 13 mm has been tried: LIP_OUT'),(SLOTS<=6,'more than 6 places have not been tried'),(FULL_AIR>=.4,'with this plate (PLATE_L) and so many places the switch "full" sits on a joint of the walls (%.1f mm too near): take one place less'%(.4-FULL_AIR)),(h['low']-h['lay']>=20,'the bed does not go down far enough: Z_LOW'),(top>=60,'the door opening is too low (DOOR_TOP), or the bed does not go down far enough (Z_LOW)'),(DOOR_TOP>=BED_250+250+PLATE_T+4,'while the bed is up, the strip stands in the door opening, %.0f mm above the table: DOOR_TOP is too low for it'%(BED_250+250+PLATE_T)),(HEAD_FREE>=1,'the print head would touch the strip: HEAD_FREE'),(LIP_OPEN-LIP[0]>=120,'the lip has too little closed steel for the silicone: LIP_OPEN')):
        if not ok: print('NO GO:',t)
