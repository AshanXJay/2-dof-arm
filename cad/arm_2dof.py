# 2-DOF direct-drive pan-tilt laser arm (SG90) - FreeCAD 1.x parametric model.
#
# Edit values in the PARAMETERS block, then either:
#   GUI:      Macro > Macros... > open this file > Execute (rebuilds and shows the assembly)
#   Headless: freecadcmd cad/build_all.py  (rebuilds FCStd, STEP and STL files)
#
# World frame at the home pose (pan = 0, tilt = 0):
#   Origin on the table under the pan axis. +Z up. Laser fires along +X.
#   Pan axis = Z through the origin. Tilt axis = Y at height PIVOT_H.
#   The beam passes through the point where both axes cross, so aiming has no offset.

import FreeCAD as App
import Part
from FreeCAD import Vector as V

# ---------------------------- PARAMETERS (mm) ----------------------------
# Tilt axis height above the table
PIVOT_H = 120.0

# SG90 servo, typical values. Local frame: shaft on Z, ear underside at z = 0.
SV_LEN = 22.7         # body length, without ears
SV_WID = 12.1         # body width
SV_EAR_SPAN = 32.4    # ear tip to ear tip
SV_EAR_T = 2.5        # ear thickness
SV_BELOW_EAR = 15.9   # case bottom to ear underside
SV_CASE_TOP = 6.8     # ear underside to top of case
SV_DOME_TOP = 11.2    # ear underside to top of gear dome
SV_SHAFT_TOP = 14.8   # ear underside to spline tip
SV_SHAFT_OFF = 5.9    # shaft centre to the nearest body end
SV_HOLE_SPACING = 27.8

# Servo horn (two-arm), typical values
HORN_TOP = 15.8       # ear underside to flat top of horn
HORN_ARM_T = 1.5
HORN_HUB_D = 7.0
HORN_HUB_BOTTOM = 11.6
# SG90 dual-arm horn outline (from the single-arm drawing; both arms identical)
HORN_TIP_LEN = 15.95  # hub centre to the end of one arm tip
HORN_TIP_R = 1.9      # arm tip radius (3.8 wide at the tip)
HORN_ROOT_W = 5.5     # arm width at the hub centre, tapering to the tip

# Laser pointer: 13 mm outside diameter (measured by the owner); length not measured yet
LASER_D = 13.0
LASER_LEN = 12.0

# Webcam: Logitech C270 (M/N V-U0018, P/N 860-000441), hung on a printed stage by its own clip.
# Clip, from the owner's sketch: a top bar with a long back leg and a short front leg, the head
# hinged in front of the front leg. Values marked (est.) are not measured yet.
CAM_CLIP_W = 35.0         # clip width (measured)
CAM_CLIP_GAP = 40.0       # inside gap between the two legs (measured)
CAM_BACK_LEG = 35.0       # back leg length below the top of the bar (measured)
CAM_FRONT_LEG = 10.0      # front leg length below the top of the bar (measured)
CAM_BAR_T = 4.0           # top bar thickness (est.)
CAM_LEG_T = 3.0           # leg thickness (est.)
CAM_HEAD_W = 73.0         # head width, Logitech's published size
CAM_HEAD_D = 22.0         # head depth, front leg to lens face (est., from the sketch)
CAM_HEAD_ABOVE = 6.0      # head top above the top of the bar (est., from the sketch)
CAM_HEAD_BELOW = 15.0     # head bottom below the top of the bar (est., from the sketch)
CAM_LENS_Y = -18.0        # lens centre from the head centre; on the left seen from the front
CAM_LENS_BELOW = 4.0      # lens centre below the top of the bar (est.)

# Camera stage: separate part that slides onto a tapered dovetail rail on the base
BASE_FRONT_EXT = 41.0     # base plate lengthened at the front for the stage and its latch
STAGE_X0 = 54.0           # back face of the stage, clear of the riser flange
STAGE_D = 38.0            # front to back; the clip legs straddle it
STAGE_W = 46.0            # side to side
STAGE_H = 40.0            # above the base plate top
STAGE_SLOT_W = 36.0       # U slot for the clip bar
LIP_IN = 1.0              # snap lips: how far they reach over each edge of the clip bar
LIP_T = 1.2               # snap lip height, with a lead-in slope on top
LIP_CL = 0.2              # gap between the clip bar top and the underside of the lips
FLEX_SLIT_W = 1.5         # slits that let the slot walls spring apart
FLEX_SLIT_D = 12.0        # slit depth below the slot floor
DT_H = 3.0                # dovetail rail height
DT_W = 14.0               # rail top width at its back end
DT_TAPER = 0.6            # rail gets this much narrower towards the front, so it wedges tight
DT_ANGLE = 30.0           # flank angle from vertical
DT_CL = 0.1               # per side, groove over rail
DT_STOP = 3.0             # solid end of the groove at the back of the stage; the stage pushes home onto it
LATCH_L = 16.0            # snap latch tongue sticking forward from the stage foot
LATCH_T = 1.6             # tongue thickness; thin so it springs up over the base edge
LATCH_W = 10.0
LATCH_Y = 14.0            # tongue centre, to one side of the dovetail and the home arrow
LATCH_GAP = 0.3           # tongue underside above the base top
LATCH_BUMP = 0.8          # how far the bump at the tongue tip drops into the base pocket
LATCH_BUMP_L = 2.5        # bump length; its back is a ramp, its front is the locking face
LATCH_POCKET_CL = 0.3     # pocket clearance around the bump

# Printing clearances
CL_POCKET = 0.25      # per side, servo pockets
CL_BORE = 0.2         # on diameter, laser bore
CL_HORN_W = 0.7       # on width, horn recess
RECESS_DEPTH = 1.5    # horn recess depth

# Screw holes
M2_PILOT = 1.7        # self-tapping M2 into a slot
EAR_SLOT_LEN = 3.4    # slot length, absorbs hole spacing differences between brands
M3_TAP = 2.7          # M3 cut directly into plastic
M3_CLEAR = 3.3
M3_PIVOT = 3.1        # tilt axle running hole in the yoke, ream with a 3 mm drill
CENTER_ACCESS_D = 5.5  # access to the horn centre screw

# Base and riser
BASE_SIZE = 140.0
BASE_T = 6.0
BASE_CORNER_INSET = 10.0
BASE_CORNER_D = 5.0
FLANGE_R = 46.0
FLANGE_T = 5.0
FLANGE_BOLT_R = 40.0
FLANGE_PIN_CL = 0.15  # diametral clearance of base plug pins inside riser holes (M3_CLEAR)
FLANGE_PIN_CHAMFER = 0.3  # top lead-in chamfer on base plug pins
COLUMN_R = 30.0
COLUMN_WALL = 4.0
COLLAR_INNER_R = 25.0
COLLAR_GAP = 0.8      # gap under the turntable, limits wobble of the servo shaft
DECK_T = 8.0
PORT_W = 18.0
PORT_H = 14.0

# Pan yoke
PLATE_T = 6.0
ARM_T = 5.0
ARM_HALF_W = 12.0
AXIS_TO_PLATE = 24.0  # tilt axis to the plate top
SERVO_ARM_ABOVE = 14.0
PIVOT_ARM_ABOVE = 10.0
REAR_X0 = -24.0
REAR_X1 = -20.0
REAR_TOP = -10.0      # relative to the tilt axis
PLATE_FRONT_X = 20.0

# Tilt cradle
CR_HALF_LEN = 14.0
CR_INNER_HALF_W = 12.0
CR_PLATE_T = 5.0
CR_BELOW = 12.0
CR_ABOVE = 9.0
CR_FLOOR_T = 3.0
PIVOT_SIDE_GAP = 4.5  # cradle to pivot arm; filled by the axle neck

# Tilt axle, part of the cradle body. Only the tip turns, loose in the yoke hole.
AXLE_NECK_D = 6.0
AXLE_TIP_D = 2.6      # runs loose in the yoke's M3_PIVOT hole
AXLE_SHOULDER_GAP = 0.3  # shoulder to yoke arm; lower it if the cradle is loose sideways
AXLE_TIP_CHAMFER = 0.5
AXLE_ENGAGE = 3.6     # tip length inside the yoke arm; short enough to drop in with the horn fitted

# Laser holder
LH_HALF_LEN = 10.0
LH_WALL = 3.0         # plastic round the laser bore
LH_PIN_X = 7.0        # two pins under the holder, pressed into the cradle floor holes
LH_PIN_Y = -9.8       # beside the bore, on the side with room in the cradle
LH_PIN_CL = 0.05      # on diameter, pin in the M3_CLEAR hole; light press fit once printed
LH_PIN_LEN = 2.8      # stops just short of the floor underside
LH_PIN_CHAMFER = 0.3
LH_PIN_WALL = 1.0     # holder plastic outside the pins
LASER_TEST_LEN = 8.0  # length of the laser fit test slice

# Pan and tilt angles for the assembly in the FCStd file
POSE_PAN = 0.0
POSE_TILT = 0.0

# ------------------------- DERIVED DIMENSIONS -------------------------
SV_FAR = SV_LEN - SV_SHAFT_OFF                    # shaft to the far body end
SV_CENTER = SV_FAR - SV_LEN / 2.0                 # shaft to body centre
HOLE_A = SV_CENTER - SV_HOLE_SPACING / 2.0        # ear hole, shaft end
HOLE_B = SV_CENTER + SV_HOLE_SPACING / 2.0        # ear hole, far end

Z_PLATE_TOP = PIVOT_H - AXIS_TO_PLATE
Z_PLATE_BOT = Z_PLATE_TOP - PLATE_T
Z_DECK = Z_PLATE_BOT + RECESS_DEPTH - HORN_TOP    # pan servo ears rest here
Z_COLLAR_TOP = Z_PLATE_BOT - COLLAR_GAP
Z_DECK_BOT = Z_DECK - DECK_T

FLANGE_HOLE_XY = FLANGE_BOLT_R * 0.7071
FLANGE_PIN_D = M3_CLEAR - FLANGE_PIN_CL           # plug pin OD matching riser's 4 M3_CLEAR holes
FLANGE_PIN_H = FLANGE_T                           # flush with top of riser flange

CR_OUTER_HALF_W = CR_INNER_HALF_W + CR_PLATE_T
Y_SERVO_ARM_IN = -31.3                            # printed yoke: do not change
Y_SERVO_ARM_OUT = Y_SERVO_ARM_IN - ARM_T
# The tilt servo is fitted last, from outside: its ears rest on the arm's outer face
Y_SERVO_EAR = Y_SERVO_ARM_OUT - SV_EAR_T          # tilt servo ear underside
Y_HORN_FLOOR = Y_SERVO_EAR + HORN_TOP
Y_CR_HORN_OUT = Y_HORN_FLOOR - RECESS_DEPTH       # outer face of the cradle's horn wall
Y_PIVOT_ARM_IN = CR_OUTER_HALF_W + PIVOT_SIDE_GAP
Y_PIVOT_ARM_OUT = Y_PIVOT_ARM_IN + ARM_T

BASE_X1 = BASE_SIZE / 2.0 + BASE_FRONT_EXT        # front edge of the base plate
STAGE_X1 = STAGE_X0 + STAGE_D
Z_STAGE_TOP = BASE_T + STAGE_H
Z_SLOT_FLOOR = Z_STAGE_TOP - (CAM_BAR_T + LIP_CL + LIP_T)
Z_BAR_TOP = Z_SLOT_FLOOR + CAM_BAR_T              # top of the clip bar when seated


# ------------------------------- HELPERS -------------------------------
def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def zcyl(r, z0, z1, x=0.0, y=0.0):
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def ycyl(r, y0, y1, x=0.0, z=0.0):
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


def xcyl(r, x0, x1, y=0.0, z=0.0):
    return Part.makeCylinder(r, x1 - x0, V(x0, y, z), V(1, 0, 0))


def union(first, *rest):
    return first.fuse(list(rest)).removeSplitter() if rest else first


def solid(shape, name):
    shape = shape.removeSplitter()
    if len(shape.Solids) != 1:
        raise ValueError("%s has %d solids, expected 1" % (name, len(shape.Solids)))
    result = shape.Solids[0]
    if not result.isValid():
        raise ValueError("%s is not a valid solid" % name)
    return result


def zslot(cx, cy, along, length, width, z0, z1):
    """Vertical-axis slot. 'along' is 'x' or 'y'."""
    half = (length - width) / 2.0
    r = width / 2.0
    if along == "x":
        parts = [box(cx - half, cx + half, cy - r, cy + r, z0, z1),
                 zcyl(r, z0, z1, cx - half, cy), zcyl(r, z0, z1, cx + half, cy)]
    else:
        parts = [box(cx - r, cx + r, cy - half, cy + half, z0, z1),
                 zcyl(r, z0, z1, cx, cy - half), zcyl(r, z0, z1, cx, cy + half)]
    return union(*parts)


def yslot(cx, cz, along, length, width, y0, y1):
    """Y-axis slot. 'along' is 'x' or 'z'."""
    half = (length - width) / 2.0
    r = width / 2.0
    if along == "x":
        parts = [box(cx - half, cx + half, y0, y1, cz - r, cz + r),
                 ycyl(r, y0, y1, cx - half, cz), ycyl(r, y0, y1, cx + half, cz)]
    else:
        parts = [box(cx - r, cx + r, y0, y1, cz - half, cz + half),
                 ycyl(r, y0, y1, cx, cz - half), ycyl(r, y0, y1, cx, cz + half)]
    return union(*parts)


def hex_nut_pocket_z(af, x, y, z0, z1):
    import math
    r = af / 2.0 / math.cos(math.radians(30))
    pts = [V(x + r * math.cos(math.radians(60 * i)),
             y + r * math.sin(math.radians(60 * i)), z0) for i in range(7)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, z1 - z0))


def port_cutter(z0):
    """Cable window through the -Y column wall, with a 45 degree roof that needs no support."""
    half = PORT_W / 2.0
    wall = z0 + PORT_H - half
    y0, y1 = -COLUMN_R - 2.0, -COLUMN_R + COLUMN_WALL + 2.0
    pts = [V(-half, y0, z0), V(half, y0, z0), V(half, y0, wall),
           V(0, y0, wall + half), V(-half, y0, wall), V(-half, y0, z0)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, y1 - y0, 0))


def dual_horn_recess_z(z0, z1, cx=0.0, cy=0.0, along="x", cl=CL_HORN_W / 2.0):
    """Recess shaped like the SG90 dual-arm horn: hub, tapered arms, round tips.
    Offset outward by cl (default CL_HORN_W / 2) on every edge; cl = 0 gives the horn itself."""
    import math
    r = HORN_TIP_R + cl
    c = HORN_TIP_LEN - HORN_TIP_R          # tip centre distance from the hub centre
    w = HORN_ROOT_W / 2.0 + cl
    # Upper side line from (0, w) tangent to the tip circle at (c, 0)
    big_l = math.hypot(c, w)
    phi = math.atan2(-w, c) + math.asin(r / big_l)
    t = math.sqrt(big_l ** 2 - r ** 2)
    tx, ty = t * math.cos(phi), w + t * math.sin(phi)

    def pt(x, y):
        return V(cx + x, cy + y, z0) if along == "x" else V(cx - y, cy + x, z0)

    parts = [zcyl(HORN_HUB_D / 2.0 + cl, z0, z1, cx, cy)]
    for s in (-1, 1):
        poly = [pt(0, -w), pt(s * tx, -ty), pt(s * tx, ty), pt(0, w), pt(0, -w)]
        parts.append(Part.Face(Part.makePolygon(poly)).extrude(V(0, 0, z1 - z0)))
        tip = pt(s * c, 0)
        parts.append(zcyl(r, z0, z1, tip.x, tip.y))
    return union(*parts)


def dual_horn_recess_y(y0, y1, cx=0.0, cz=0.0):
    """Dual-arm horn recess in a face normal to Y, arms along X."""
    # Rotating +90 deg about X maps z -> y as y = -z, so build over z in [-y1, -y0]
    cut = dual_horn_recess_z(-y1, -y0)
    cut.rotate(V(0, 0, 0), V(1, 0, 0), 90)
    cut.translate(V(cx, 0, cz))
    return cut


def horn_pilot_slots_z(z0, z1):
    return union(zslot(-9.5, 0, "x", 8.0, M2_PILOT - 0.2, z0, z1),
                 zslot(9.5, 0, "x", 8.0, M2_PILOT - 0.2, z0, z1))


# -------------------------------- PARTS --------------------------------
def make_base_plate():
    half = BASE_SIZE / 2.0
    front = BASE_X1
    shape = box(-half, front, -half, half, 0, BASE_T)
    corner = half - BASE_CORNER_INSET
    cuts = []
    for cx in (-corner, front - BASE_CORNER_INSET):
        for sy in (-1, 1):
            cuts.append(zcyl(BASE_CORNER_D / 2.0, -1, BASE_T + 1, cx, sy * corner))
    # Engraved arrow on the top face pointing at the laser's home direction, ahead of the stage
    pts = [V(front - 2, 0, BASE_T - 0.6), V(front - 12, 5, BASE_T - 0.6),
           V(front - 12, -5, BASE_T - 0.6), V(front - 2, 0, BASE_T - 0.6)]
    cuts.append(Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, 2)))
    # Pocket the stage latch bump clicks into when the stage is fully home
    tip = STAGE_X1 + LATCH_L
    c = LATCH_POCKET_CL
    cuts.append(box(tip - LATCH_BUMP_L - c, tip + c, LATCH_Y - LATCH_W / 2.0 - c, LATCH_Y + LATCH_W / 2.0 + c,
                    BASE_T - LATCH_BUMP - 0.4, BASE_T + 1))
    base = shape.cut(cuts)
    base = union(base, dovetail(0.0, 0.0))
    # Four building-block plug pins matching the riser's four M3_CLEAR flange holes
    pins = []
    pin_r = FLANGE_PIN_D / 2.0
    chamfer = min(FLANGE_PIN_CHAMFER, pin_r * 0.5, FLANGE_PIN_H * 0.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            px, py = sx * FLANGE_HOLE_XY, sy * FLANGE_HOLE_XY
            pins.append(zcyl(pin_r, BASE_T - 0.5, BASE_T + FLANGE_PIN_H - chamfer, px, py))
            if chamfer > 0:
                pins.append(Part.makeCone(
                    pin_r, pin_r - chamfer, chamfer,
                    V(px, py, BASE_T + FLANGE_PIN_H - chamfer), V(0, 0, 1)))
    return solid(union(base, *pins), "base_plate")


def make_riser():
    z_bot = BASE_T
    shape = union(zcyl(FLANGE_R, z_bot, z_bot + FLANGE_T),
                  zcyl(COLUMN_R, z_bot, Z_COLLAR_TOP))
    inner_r = COLUMN_R - COLUMN_WALL
    pocket_r = ((SV_FAR + CL_POCKET) ** 2 + (SV_WID / 2.0 + CL_POCKET) ** 2) ** 0.5 + 0.8
    z_cone_bot = Z_DECK_BOT - (inner_r - pocket_r)
    cuts = [
        zcyl(inner_r, z_bot - 1, z_cone_bot),
        Part.makeCone(inner_r, pocket_r, Z_DECK_BOT - z_cone_bot, V(0, 0, z_cone_bot), V(0, 0, 1)),
        zcyl(COLLAR_INNER_R, Z_DECK, Z_COLLAR_TOP + 1),
        box(-SV_SHAFT_OFF - CL_POCKET, SV_FAR + CL_POCKET,
            -SV_WID / 2.0 - CL_POCKET, SV_WID / 2.0 + CL_POCKET,
            Z_DECK_BOT - 1, Z_DECK + 1),
        zslot(HOLE_A, 0, "x", EAR_SLOT_LEN, M2_PILOT, Z_DECK - 7, Z_DECK + 1),
        zslot(HOLE_B, 0, "x", EAR_SLOT_LEN, M2_PILOT, Z_DECK - 7, Z_DECK + 1),
        port_cutter(z_bot + FLANGE_T + 2),
        port_cutter(z_bot + 36),
    ]
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(zcyl(M3_CLEAR / 2.0, z_bot - 1, z_bot + FLANGE_T + 1,
                             sx * FLANGE_HOLE_XY, sy * FLANGE_HOLE_XY))
    return solid(shape.cut(cuts), "riser")


def make_pan_yoke():
    H = PIVOT_H
    plate = union(zcyl(COLUMN_R, Z_PLATE_BOT, Z_PLATE_TOP),
                  box(REAR_X0, PLATE_FRONT_X, Y_SERVO_ARM_OUT, Y_PIVOT_ARM_OUT,
                      Z_PLATE_BOT, Z_PLATE_TOP))
    servo_arm = union(
        box(-ARM_HALF_W, ARM_HALF_W, Y_SERVO_ARM_OUT, Y_SERVO_ARM_IN, Z_PLATE_TOP, H + SERVO_ARM_ABOVE),
        box(REAR_X0, -ARM_HALF_W + 0.01, Y_SERVO_ARM_OUT, Y_SERVO_ARM_IN, Z_PLATE_TOP, H + REAR_TOP))
    pivot_arm = union(
        box(-ARM_HALF_W, ARM_HALF_W, Y_PIVOT_ARM_IN, Y_PIVOT_ARM_OUT, Z_PLATE_TOP, H + PIVOT_ARM_ABOVE),
        box(REAR_X0, -ARM_HALF_W + 0.01, Y_PIVOT_ARM_IN, Y_PIVOT_ARM_OUT, Z_PLATE_TOP, H + REAR_TOP))
    rear_wall = box(REAR_X0, REAR_X1, Y_SERVO_ARM_OUT, Y_PIVOT_ARM_OUT, Z_PLATE_TOP, H + REAR_TOP)
    shape = union(plate, servo_arm, pivot_arm, rear_wall)
    cuts = [
        zcyl(CENTER_ACCESS_D / 2.0, Z_PLATE_BOT - 1, Z_PLATE_TOP + 1),
        dual_horn_recess_z(Z_PLATE_BOT - 1, Z_PLATE_BOT + RECESS_DEPTH),
        horn_pilot_slots_z(Z_PLATE_BOT - 1, Z_PLATE_TOP + 1),
        # Tilt servo window; the servo's far end points down
        box(-SV_WID / 2.0 - CL_POCKET, SV_WID / 2.0 + CL_POCKET,
            Y_SERVO_ARM_OUT - 1, Y_SERVO_ARM_IN + 1,
            H - SV_FAR - CL_POCKET, H + SV_SHAFT_OFF + CL_POCKET),
        yslot(0, H - HOLE_A, "z", EAR_SLOT_LEN, M2_PILOT, Y_SERVO_ARM_OUT - 1, Y_SERVO_ARM_IN + 1),
        yslot(0, H - HOLE_B, "z", EAR_SLOT_LEN, M2_PILOT, Y_SERVO_ARM_OUT - 1, Y_SERVO_ARM_IN + 1),
        ycyl(M3_PIVOT / 2.0, Y_PIVOT_ARM_IN - 1, Y_PIVOT_ARM_OUT + 1, 0, H),
    ]
    return solid(shape.cut(cuts), "pan_yoke")


def make_tilt_cradle():
    """One-piece cradle with the fixed tilt axle."""
    H = PIVOT_H
    L = CR_HALF_LEN
    W_OUT = CR_OUTER_HALF_W
    W_IN = CR_INNER_HALF_W
    y_horn_in = Y_CR_HORN_OUT + CR_PLATE_T
    y_shoulder = Y_PIVOT_ARM_IN - AXLE_SHOULDER_GAP
    y_end = Y_PIVOT_ARM_IN + AXLE_ENGAGE
    y_tip = y_end - AXLE_TIP_CHAMFER
    r = AXLE_TIP_D / 2.0
    shape = union(
        box(-L, L, Y_CR_HORN_OUT, y_horn_in, H - CR_BELOW, H + CR_ABOVE),
        box(-L, L, W_IN, W_OUT, H - CR_BELOW, H + CR_ABOVE),
        box(-L, L, Y_CR_HORN_OUT, W_OUT, H - CR_BELOW, H - CR_BELOW + CR_FLOOR_T),
        ycyl(AXLE_NECK_D / 2.0, W_OUT - 1, y_shoulder, 0, H),
        ycyl(r, y_shoulder - 1, y_tip, 0, H),
        Part.makeCone(r, r - AXLE_TIP_CHAMFER, AXLE_TIP_CHAMFER, V(0, y_tip, H), V(0, 1, 0)))
    cuts = [
        # Dual-arm horn recess in the outer face; the arm tips run out past the cradle ends
        dual_horn_recess_y(Y_CR_HORN_OUT - 1, Y_HORN_FLOOR, 0, H),
        ycyl(CENTER_ACCESS_D / 2.0, Y_CR_HORN_OUT - 1, y_horn_in + 1, 0, H),
        yslot(-9.5, H, "x", 8.0, M2_PILOT - 0.2, Y_CR_HORN_OUT - 1, y_horn_in + 1),
        yslot(9.5, H, "x", 8.0, M2_PILOT - 0.2, Y_CR_HORN_OUT - 1, y_horn_in + 1),
        # Holes for the laser holder's two pins
        zcyl(M3_CLEAR / 2.0, H - CR_BELOW - 1, H - CR_BELOW + CR_FLOOR_T + 1, -LH_PIN_X, LH_PIN_Y),
        zcyl(M3_CLEAR / 2.0, H - CR_BELOW - 1, H - CR_BELOW + CR_FLOOR_T + 1, LH_PIN_X, LH_PIN_Y),
    ]
    return solid(shape.cut(cuts), "tilt_cradle")


def make_laser_holder():
    H = PIVOT_H
    z_bot = H - CR_BELOW + CR_FLOOR_T
    r_bore = (LASER_D + CL_BORE) / 2.0
    top = H + r_bore + LH_WALL
    y_side = r_bore + LH_WALL
    pin_r = (M3_CLEAR - LH_PIN_CL) / 2.0
    y_pin_side = LH_PIN_Y - pin_r - LH_PIN_WALL
    shape = box(-LH_HALF_LEN, LH_HALF_LEN, y_pin_side, y_side, z_bot, top)
    cuts = [
        xcyl(r_bore, -LH_HALF_LEN - 1, LH_HALF_LEN + 1, 0, H),
        zcyl(M3_TAP / 2.0, H, top + 1),  # set screw onto the barrel
    ]
    shape = shape.cut(cuts)
    pins = []
    z_tip = z_bot - LH_PIN_LEN
    for x in (-LH_PIN_X, LH_PIN_X):
        pins.append(zcyl(pin_r, z_tip + LH_PIN_CHAMFER, z_bot + 0.01, x, LH_PIN_Y))
        pins.append(Part.makeCone(pin_r - LH_PIN_CHAMFER, pin_r, LH_PIN_CHAMFER,
                                  V(x, LH_PIN_Y, z_tip), V(0, 0, 1)))
    return solid(union(shape, *pins), "laser_holder")


def make_laser_fit_test():
    """Short slice of the laser holder through its set screw: checks the bore and the screw."""
    half = LASER_TEST_LEN / 2.0
    keep = box(-half, half, -50, 50, 0, 300)
    return solid(make_laser_holder().common(keep), "laser_fit_test")


def dovetail(cl, extra_h):
    """Tapered dovetail along X under the camera stage: widest at the back, narrower at the front,
    so the stage slides on freely from the front and wedges tight when pushed home.
    cl = 0 gives the rail on the base; cl > 0 gives the groove cut into the stage."""
    import math
    x0, x1 = STAGE_X0 + DT_STOP, STAGE_X1 + (1.0 if cl else 0.0)
    flank = DT_H * math.tan(math.radians(DT_ANGLE))

    def section(x):
        w = DT_W - DT_TAPER * (x - x0) / STAGE_D
        top, root = w / 2.0 + cl, w / 2.0 - flank + cl
        z0, z1 = BASE_T - (1.0 if cl else 0.01), BASE_T + DT_H + extra_h
        pts = [V(x, -root, z0), V(x, root, z0), V(x, root, BASE_T),
               V(x, top, z1), V(x, -top, z1), V(x, -root, BASE_T), V(x, -root, z0)]
        return Part.makePolygon(pts)

    return Part.makeLoft([section(x0), section(x1)], True, True)


def stage_body(z_bot):
    """Stage block from z_bot up to Z_STAGE_TOP, with the U slot, snap lips and flex slits."""
    half_w, half_s = STAGE_W / 2.0, STAGE_SLOT_W / 2.0
    shape = box(STAGE_X0, STAGE_X1, -half_w, half_w, z_bot, Z_STAGE_TOP)
    cuts = [box(STAGE_X0 - 1, STAGE_X1 + 1, -half_s, half_s, Z_SLOT_FLOOR, Z_STAGE_TOP + 1)]
    for sy in (-1, 1):
        y0, y1 = sorted((sy * half_s, sy * (half_s + FLEX_SLIT_W)))
        cuts.append(box(STAGE_X0 - 1, STAGE_X1 + 1, y0, y1,
                        Z_SLOT_FLOOR - FLEX_SLIT_D, Z_STAGE_TOP + 1))
    shape = shape.cut(cuts)
    lips = []
    z_lip = Z_BAR_TOP + LIP_CL
    for sy in (-1, 1):
        wall = sy * (half_s + FLEX_SLIT_W)
        tip = sy * (half_s - LIP_IN)
        pts = [V(STAGE_X0, wall, z_lip), V(STAGE_X0, tip, z_lip),
               V(STAGE_X0, wall, Z_STAGE_TOP), V(STAGE_X0, wall, z_lip)]
        lips.append(Part.Face(Part.makePolygon(pts)).extrude(V(STAGE_D, 0, 0)))
    return union(shape, *lips)


def make_camera_stage():
    """Block the C270 clip hangs on, like the top of a monitor. Three things hold the camera:
    the U slot stops it sliding sideways or twisting, the 38 mm block between the clip legs
    stops it rocking front to back, and the snap lips over the bar edges stop it lifting off.
    Spread the slot walls with your thumbs to take the camera off."""
    shape = stage_body(BASE_T).cut(dovetail(DT_CL, 0.2))
    # Snap latch: a springy tongue forward from the stage foot. Its tip bump rides up over the
    # base front edge and clicks into a pocket when the stage is home, so it cannot slide forward.
    # Lift the tongue tip to release.
    z0 = BASE_T + LATCH_GAP
    y0, y1 = LATCH_Y - LATCH_W / 2.0, LATCH_Y + LATCH_W / 2.0
    tip = STAGE_X1 + LATCH_L
    tongue = box(STAGE_X1 - 0.01, tip, y0, y1, z0, z0 + LATCH_T)
    low = BASE_T - LATCH_BUMP
    pts = [V(tip, y0, z0 + 0.01), V(tip, y0, low), V(tip - 1.0, y0, low),
           V(tip - LATCH_BUMP_L, y0, z0 + 0.01), V(tip, y0, z0 + 0.01)]
    bump = Part.Face(Part.makePolygon(pts)).extrude(V(0, LATCH_W, 0))
    return solid(union(shape, tongue, bump), "camera_stage")


def make_camera_fit_test():
    """Top 20 mm of the stage, hollow underneath: checks the clip snap and leg fit cheaply."""
    z_bot = Z_STAGE_TOP - 20.0
    shape = stage_body(z_bot)
    pocket = box(STAGE_X0 + 4, STAGE_X1 - 4, -STAGE_SLOT_W / 2.0 + 2, STAGE_SLOT_W / 2.0 - 2,
                 z_bot - 1, Z_SLOT_FLOOR - 3)
    return solid(shape.cut(pocket), "camera_fit_test")


def make_fit_test():
    """Small plate with every critical fit, to test on the real parts before the full print."""
    t = 5.0
    shape = box(-14, 62, -19, 19, 0, t)
    cuts = [
        box(-SV_SHAFT_OFF - CL_POCKET, SV_FAR + CL_POCKET,
            -SV_WID / 2.0 - CL_POCKET, SV_WID / 2.0 + CL_POCKET, -1, t + 1),
        zslot(HOLE_A, 0, "x", EAR_SLOT_LEN, M2_PILOT, -1, t + 1),
        zslot(HOLE_B, 0, "x", EAR_SLOT_LEN, M2_PILOT, -1, t + 1),
    ]
    # Dual-arm horn recess along the plate's short side
    cuts.append(dual_horn_recess_z(t - RECESS_DEPTH, t + 1, 40, 0, along="y"))
    cuts.append(zcyl(CENTER_ACCESS_D / 2.0, -1, t + 1, 40, 0))
    cuts.append(zcyl((LASER_D + CL_BORE) / 2.0, -1, t + 1, 54, -5))
    cuts.append(zcyl(M3_PIVOT / 2.0, -1, t + 1, 54, 6))
    return solid(shape.cut(cuts), "fit_test")


def make_horn_fit_test():
    """Small plate with only the dual-arm horn recess, for a quick horn fit check."""
    t = RECESS_DEPTH + 1.5
    half_l = HORN_TIP_LEN + CL_HORN_W / 2.0 + 2.5
    half_w = (HORN_HUB_D + CL_HORN_W) / 2.0 + 2.5
    shape = box(-half_l, half_l, -half_w, half_w, 0, t)
    cuts = [dual_horn_recess_z(t - RECESS_DEPTH, t + 1),
            zcyl(CENTER_ACCESS_D / 2.0, -1, t + 1)]
    return solid(shape.cut(cuts), "horn_fit_test")


# ----------------------- NON-PRINTED PARTS, FOR CHECKS -----------------------
def make_servo_local():
    half_w = SV_WID / 2.0
    ear0 = SV_CENTER - SV_EAR_SPAN / 2.0
    ear1 = SV_CENTER + SV_EAR_SPAN / 2.0
    return union(
        box(-SV_SHAFT_OFF, SV_FAR, -half_w, half_w, -SV_BELOW_EAR, SV_CASE_TOP),
        box(ear0, ear1, -half_w, half_w, 0, SV_EAR_T),
        zcyl(half_w, SV_CASE_TOP - 0.01, SV_DOME_TOP),
        zcyl(2.4, SV_DOME_TOP - 0.01, SV_SHAFT_TOP))


def make_horn_local():
    return union(
        dual_horn_recess_z(HORN_TOP - HORN_ARM_T, HORN_TOP, cl=0.0),
        zcyl(HORN_HUB_D / 2.0, HORN_HUB_BOTTOM, HORN_TOP))


def make_webcam():
    """C270 envelope hung on the stage: clip bar in the slot, legs either side, head in front."""
    back_in = STAGE_X0 - (CAM_CLIP_GAP - STAGE_D) / 2.0     # inner face of the back leg
    front_in = back_in + CAM_CLIP_GAP                       # inner face of the front leg
    xb0, xb1 = back_in - CAM_LEG_T, front_in + CAM_LEG_T
    hw = CAM_CLIP_W / 2.0
    bar = box(xb0, xb1, -hw, hw, Z_SLOT_FLOOR, Z_BAR_TOP)
    back_leg = box(xb0, back_in, -hw, hw, Z_BAR_TOP - CAM_BACK_LEG, Z_BAR_TOP)
    front_leg = box(front_in, xb1, -hw, hw, Z_BAR_TOP - CAM_FRONT_LEG, Z_BAR_TOP)
    head = box(xb1, xb1 + CAM_HEAD_D, -CAM_HEAD_W / 2.0, CAM_HEAD_W / 2.0,
               Z_BAR_TOP - CAM_HEAD_BELOW, Z_BAR_TOP + CAM_HEAD_ABOVE)
    lens = xcyl(5.0, xb1 + CAM_HEAD_D - 0.01, xb1 + CAM_HEAD_D + 1.5, CAM_LENS_Y,
                Z_BAR_TOP - CAM_LENS_BELOW)
    return union(bar, back_leg, front_leg, head, lens)


def _tilt_servo_matrix():
    # Local X to world -Z, local Y to world -X, local Z to world +Y
    return App.Matrix(0, -1, 0, 0,
                      0, 0, 1, Y_SERVO_EAR,
                      -1, 0, 0, PIVOT_H,
                      0, 0, 0, 1)


def _apply(shape, matrix):
    out = shape.copy()
    out.Placement = App.Placement(matrix).multiply(out.Placement)
    return out


def make_vitamins():
    """Returns {name: (shape, group)}. group is 'fixed', 'pan' or 'tilt'."""
    m_pan = App.Matrix()
    m_pan.move(V(0, 0, Z_DECK))
    m_tilt = _tilt_servo_matrix()
    # The tilt horn is fitted with its arms along the cradle recess (world X at home)
    tilt_horn = make_horn_local()
    tilt_horn.rotate(V(0, 0, 0), V(0, 0, 1), 90)
    laser = xcyl(LASER_D / 2.0, LH_HALF_LEN - LASER_LEN, LH_HALF_LEN, 0, PIVOT_H)
    return {
        "pan_servo": (_apply(make_servo_local(), m_pan), "fixed"),
        "pan_horn": (_apply(make_horn_local(), m_pan), "pan"),
        "tilt_servo": (_apply(make_servo_local(), m_tilt), "pan"),
        "tilt_horn": (_apply(tilt_horn, m_tilt), "tilt"),
        "laser": (laser, "tilt"),
        "webcam": (make_webcam(), "fixed"),
    }


def make_printed_parts():
    """Returns {name: (shape, group)} in world coordinates at the home pose."""
    return {
        "base_plate": (make_base_plate(), "fixed"),
        "riser": (make_riser(), "fixed"),
        "pan_yoke": (make_pan_yoke(), "pan"),
        "tilt_cradle": (make_tilt_cradle(), "tilt"),
        "laser_holder": (make_laser_holder(), "tilt"),
        "camera_stage": (make_camera_stage(), "fixed"),
    }


def pose_placement(group, pan_deg, tilt_deg):
    """Placement for a moving group. Positive tilt raises the laser."""
    p_pan = App.Placement(V(0, 0, 0), App.Rotation(V(0, 0, 1), pan_deg))
    p_tilt = App.Placement(V(0, 0, PIVOT_H), App.Rotation(V(0, 1, 0), -tilt_deg),
                           V(0, 0, 0))
    centre = App.Placement(V(0, 0, -PIVOT_H), App.Rotation())
    if group == "fixed":
        return App.Placement()
    if group == "pan":
        return p_pan
    return p_pan.multiply(p_tilt).multiply(centre)


def posed(shape, group, pan_deg, tilt_deg):
    out = shape.copy()
    out.Placement = pose_placement(group, pan_deg, tilt_deg).multiply(out.Placement)
    return out


def print_orientation(name, shape):
    """Part moved to its recommended print pose, sitting on z = 0 and centred in XY."""
    out = shape.copy()
    if name in ("laser_holder", "laser_fit_test"):
        # Front face on the bed, so the laser bore prints vertical and truly round
        out.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(0, 1, 0), 90)).multiply(out.Placement)
    elif name in ("camera_stage", "camera_fit_test"):
        # On its side, so the slot walls flex along the layers instead of across them
        out.Placement = App.Placement(V(0, 0, 0), App.Rotation(V(1, 0, 0), 90)).multiply(out.Placement)
    bb = out.BoundBox
    move = App.Placement(V(-bb.Center.x, -bb.Center.y, -bb.ZMin), App.Rotation())
    out.Placement = move.multiply(out.Placement)
    return out


COLORS = {
    "base_plate": (0.25, 0.27, 0.30), "riser": (0.20, 0.45, 0.70),
    "pan_yoke": (0.90, 0.55, 0.15), "tilt_cradle": (0.20, 0.65, 0.40),
    "laser_holder": (0.80, 0.25, 0.25), "pan_servo": (0.15, 0.25, 0.70),
    "tilt_servo": (0.15, 0.25, 0.70), "pan_horn": (0.95, 0.95, 0.95),
    "tilt_horn": (0.95, 0.95, 0.95), "laser": (0.75, 0.55, 0.20),
    "camera_stage": (0.95, 0.80, 0.20),
    "webcam": (0.12, 0.12, 0.13),
}


def parameter_table():
    return {k: v for k, v in sorted(globals().items())
            if k.isupper() and isinstance(v, (int, float)) and not isinstance(v, bool)}


def build_document(doc_name="arm_2dof", pan=None, tilt=None):
    pan = POSE_PAN if pan is None else pan
    tilt = POSE_TILT if tilt is None else tilt
    doc = App.newDocument(doc_name)
    sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
    sheet.set("A1", "Parameter (edit in cad/arm_2dof.py)")
    sheet.set("B1", "Value")
    for row, (key, value) in enumerate(parameter_table().items(), start=2):
        sheet.set("A%d" % row, key)
        sheet.set("B%d" % row, str(value))
    printed = doc.addObject("App::DocumentObjectGroup", "Printed_Parts")
    bought = doc.addObject("App::DocumentObjectGroup", "Non_Printed_Reference")
    for names, group in ((make_printed_parts(), printed), (make_vitamins(), bought)):
        for name, (shape, motion) in names.items():
            obj = doc.addObject("Part::Feature", name)
            obj.Shape = posed(shape, motion, pan, tilt)
            group.addObject(obj)
            if App.GuiUp:
                obj.ViewObject.ShapeColor = COLORS.get(name, (0.7, 0.7, 0.7))
    tester = doc.addObject("Part::Feature", "fit_test_print_only")
    tester.Shape = make_fit_test()
    tester.Placement = App.Placement(V(0, 0, -30), App.Rotation())
    printed.addObject(tester)
    if App.GuiUp:
        tester.ViewObject.Visibility = False
    doc.recompute()
    return doc


if __name__ == "__main__":
    document = build_document()
    if App.GuiUp:
        import FreeCADGui
        App.setActiveDocument(document.Name)
        view = FreeCADGui.getDocument(document.Name).activeView()
        if view is not None:
            view.viewIsometric()
            view.fitAll()
