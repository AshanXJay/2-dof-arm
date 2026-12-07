# Design checks: run with  freecadcmd cad/verify.py  (after build_all.py)
import glob
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import FreeCAD as App
import Mesh
import Part
import arm_2dof as arm
from FreeCAD import Vector as V

ROOT = os.path.dirname(HERE)
BED_MM = 220.0
OVERLAP_LIMIT = 0.5  # mm3
EXPECTED = {frozenset(p) for p in (("pan_servo", "pan_horn"), ("tilt_servo", "tilt_horn"))}
failures = []


def check(ok, text):
    print(("PASS  " if ok else "FAIL  ") + text)
    if not ok:
        failures.append(text)


items = dict(arm.make_printed_parts())
items.update(arm.make_vitamins())

print("--- Dimensions")
print("tilt axis height %.1f, deck %.1f, plate %.1f-%.1f, collar top %.1f" % (
    arm.PIVOT_H, arm.Z_DECK, arm.Z_PLATE_BOT, arm.Z_PLATE_TOP, arm.Z_COLLAR_TOP))
check(100 <= arm.PIVOT_H <= 150, "tilt axis is 10-15 cm above the table")

print("--- Collisions over the full travel")
pans = (-90, -45, 0, 45, 90)
tilts = (-90, -60, -30, 0, 30, 60, 90)
worst = {}
for pan, tilt in itertools.product(pans, tilts):
    shapes = {n: arm.posed(s, g, pan, tilt) for n, (s, g) in items.items()}
    for a, b in itertools.combinations(shapes, 2):
        if frozenset((a, b)) in EXPECTED:
            continue
        if items[a][1] == items[b][1] and (pan, tilt) != (0, 0):
            continue  # parts moving together only need checking once
        if not shapes[a].BoundBox.intersect(shapes[b].BoundBox):
            continue
        vol = shapes[a].common(shapes[b]).Volume
        if vol > worst.get((a, b), (0.0,))[0]:
            worst[(a, b)] = (vol, pan, tilt)
hits = {k: v for k, v in worst.items() if v[0] > OVERLAP_LIMIT}
for (a, b), (vol, pan, tilt) in hits.items():
    print("   %s / %s: %.2f mm3 at pan %d, tilt %d" % (a, b, vol, pan, tilt))
check(not hits, "no collisions in %d poses" % (len(pans) * len(tilts)))

print("--- Beam path")
beam_block = None
for down in range(0, 90):
    beam = arm.xcyl(0.5, arm.LH_HALF_LEN + 0.1, 800.0, 0, arm.PIVOT_H)
    beam = arm.posed(beam, "tilt", 0, -down)
    blocked = False
    for name in ("pan_yoke", "riser", "pan_servo", "tilt_servo", "pan_horn", "webcam", "camera_stage"):
        shape, group = items[name]
        if beam.common(arm.posed(shape, group, 0, 0)).Volume > 0.01:
            blocked = name
            break
    if blocked:
        beam_block = (down, blocked)
        break
if beam_block:
    down, name = beam_block
    reach = arm.PIVOT_H / math.tan(math.radians(down))
    print("   first blocked at %d deg down by %s; nearest table point %.0f mm from the pan axis" % (
        down, name, reach))
else:
    down, reach = 90, 0.0
need = math.degrees(math.atan2(arm.PIVOT_H, 300.0))
far = math.degrees(math.atan2(arm.PIVOT_H, 500.0))
print("   table targets 300-500 mm away need %.1f-%.1f deg down" % (far, need))
check(down > need and reach < 300.0, "beam reaches table targets at 30-50 cm")

print("--- Camera stage")
gap = (arm.CAM_CLIP_GAP - arm.STAGE_D) / 2.0
check(0.5 <= gap <= 1.5, "clip legs clear the stage by %.2f mm each side" % gap)
check(arm.STAGE_SLOT_W > arm.CAM_CLIP_W, "clip bar (%.1f) fits the U slot (%.1f)" % (arm.CAM_CLIP_W, arm.STAGE_SLOT_W))
capture = arm.CAM_CLIP_W / 2.0 - (arm.STAGE_SLOT_W / 2.0 - arm.LIP_IN)
check(0.3 <= capture <= 1.0, "snap lips reach %.2f mm over each edge of the clip bar" % capture)
leg_gap = arm.Z_BAR_TOP - arm.CAM_BACK_LEG - arm.BASE_T
check(leg_gap >= 2.0, "back leg of the clip stops %.1f mm above the base plate" % leg_gap)
strain = 1.5 * arm.LATCH_T * (arm.LATCH_BUMP + arm.LATCH_GAP) / arm.LATCH_L ** 2
check(strain <= 0.015, "stage latch tongue bends to %.2f%% strain riding over the base edge (PLA limit about 2%%)" % (strain * 100))
pocket_wall = arm.BASE_X1 - (arm.STAGE_X1 + arm.LATCH_L + arm.LATCH_POCKET_CL)
check(pocket_wall >= 2.0, "base plate keeps %.1f mm of material in front of the latch pocket" % pocket_wall)
check(arm.LATCH_Y - arm.LATCH_W / 2.0 > arm.DT_W / 2.0 + arm.DT_CL + 0.5,
      "latch tongue is clear of the dovetail groove")
cam_bb = items["webcam"][0].BoundBox
for down in (22, 25):
    beam_z = arm.PIVOT_H - cam_bb.XMax * math.tan(math.radians(down))
    check(beam_z - cam_bb.ZMax >= 3.0,
          "beam at %d deg down passes %.1f mm over the camera head" % (down, beam_z - cam_bb.ZMax))
print("   lens about %.0f mm above the table, %.0f mm in front of the pan axis" % (
    arm.Z_BAR_TOP - arm.CAM_LENS_BELOW, cam_bb.XMax))

print("--- Solids and meshes")
for path in sorted(glob.glob(os.path.join(ROOT, "stl", "*.stl"))):
    name = os.path.basename(path)
    mesh = Mesh.Mesh(path)
    bb = mesh.BoundBox
    check(mesh.isSolid() and not mesh.hasNonManifolds() and mesh.countComponents() == 1,
          "%s is one watertight mesh" % name)
    check(not mesh.hasSelfIntersections(), "%s has no self-intersections" % name)
    check(max(bb.XLength, bb.YLength) <= BED_MM and bb.ZLength <= BED_MM,
          "%s fits a %d mm bed (%.0f x %.0f x %.0f)" % (name, BED_MM, bb.XLength, bb.YLength, bb.ZLength))
    check(abs(bb.ZMin) < 1e-3, "%s sits on z = 0" % name)
    # Downward faces steeper than 45 degrees and not on the bed would need bridging or support
    area = 0.0
    z_seen = []
    for facet in mesh.Facets:
        nz = facet.Normal.z
        lowest = min(p[2] for p in facet.Points)
        if nz < -0.7072 and lowest > 0.3:
            area += facet.Area
            z_seen.append(lowest)
    span = "z %.1f-%.1f" % (min(z_seen), max(z_seen)) if z_seen else "-"
    print("      overhang faces: %.0f mm2 (%s), volume %.1f cm3, about %.0f g solid PLA" % (
        area, span, mesh.Volume / 1000.0, mesh.Volume / 1000.0 * 1.24))

print("--- Wall thickness at the screw holes")
ear_edge = arm.SV_WID / 2.0 + arm.CL_POCKET
check(arm.ARM_HALF_W - ear_edge >= 4.0, "servo arm side wall is %.2f mm" % (arm.ARM_HALF_W - ear_edge))
check(arm.PIVOT_H - arm.AXIS_TO_PLATE < arm.PIVOT_H - arm.HOLE_B - arm.M2_PILOT,
      "lower ear slot is clear of the yoke plate")
r_bore = (arm.LASER_D + arm.CL_BORE) / 2.0
under = (arm.PIVOT_H - r_bore) - (arm.PIVOT_H - arm.CR_BELOW + arm.CR_FLOOR_T)
check(under >= 1.5, "holder keeps %.2f mm of plastic under the laser bore" % under)
z_floor = arm.PIVOT_H - arm.CR_BELOW
pin_d = arm.M3_CLEAR - arm.LH_PIN_CL
check(0 < arm.LH_PIN_CL <= 0.1, "holder pins (%.2f mm) are a light press fit in the cradle holes (%.2f mm)" % (
    pin_d, arm.M3_CLEAR))
check(arm.LH_PIN_LEN < arm.CR_FLOOR_T, "holder pins (%.1f mm) do not stick out under the cradle floor (%.1f mm)" % (
    arm.LH_PIN_LEN, arm.CR_FLOOR_T))
seated = 0
for x in (-arm.LH_PIN_X, arm.LH_PIN_X):
    probe = arm.zcyl(pin_d / 2.0 - 0.05, z_floor + arm.CR_FLOOR_T - arm.LH_PIN_LEN + 0.5,
                     z_floor + arm.CR_FLOOR_T - 0.1, x, arm.LH_PIN_Y)
    if (probe.common(items["laser_holder"][0]).Volume > 0.9 * probe.Volume
            and probe.common(items["tilt_cradle"][0]).Volume < 1e-4):
        seated += 1
check(seated == 2, "both holder pins sit inside the cradle floor holes (%d/2)" % seated)

print("--- Assembly order")


def overlap(names, dy, dz, others):
    worst_vol = 0.0
    for a in names:
        moved = items[a][0].copy()
        moved.translate(V(0, dy, dz))
        worst_vol = max([worst_vol] + [moved.common(items[b][0]).Volume for b in others])
    return worst_vol


ENTRY = -(arm.AXLE_ENGAGE + 0.2)  # cradle shifted towards the servo arm, axle tip clear of the pivot arm
cradle = ["tilt_cradle", "tilt_horn"]
vol = max(overlap(cradle, ENTRY, dz, ["pan_yoke"]) for dz in range(0, 61))
check(vol < 0.01, "one-piece cradle with horn and axle drops in before the servo (overlap %.3f mm3)" % vol)
vol = max(overlap(cradle, ENTRY * i / 20.0, 0, ["pan_yoke"]) for i in range(21))
check(vol < 0.01, "axle slides into the closed yoke hole (overlap %.3f mm3)" % vol)
vol = max(overlap(["tilt_servo"], -float(dy), 0, ["pan_yoke", "tilt_cradle"]) for dy in range(0, 31))
check(vol < 0.01, "tilt servo then goes in from outside (overlap %.3f mm3)" % vol)
check(overlap(["tilt_servo"], 0.5, 0, ["pan_yoke"]) > 1.0, "servo ears rest on the outer face of the arm")
check(overlap(["tilt_cradle"], 1.0, 0, ["pan_yoke"]) > 1.0, "axle shoulder is stopped by the yoke arm")
hub_gap = arm.HORN_HUB_BOTTOM - arm.SV_DOME_TOP
check(arm.AXLE_ENGAGE - hub_gap >= 2.5, "axle stays at least %.1f mm in the hole once the servo is fitted" % (arm.AXLE_ENGAGE - hub_gap))
check(0.35 <= arm.M3_PIVOT - arm.AXLE_TIP_D <= 0.7,
      "axle tip %.1f mm is loose in the %.1f mm yoke hole" % (arm.AXLE_TIP_D, arm.M3_PIVOT))

print("--- Base-to-riser plug fit")
pin_radial_gap = (arm.M3_CLEAR - arm.FLANGE_PIN_D) / 2.0
check(0.05 <= pin_radial_gap <= 0.25,
      "base plug pins (%.2f mm) fit riser flange holes (%.2f mm) with %.3f mm radial clearance" % (
          arm.FLANGE_PIN_D, arm.M3_CLEAR, pin_radial_gap))
base_shape = items["base_plate"][0]
riser_shape = items["riser"][0]
check(abs(base_shape.BoundBox.ZMax - (arm.BASE_T + arm.FLANGE_T)) < 1e-4,
      "base plug pins sit flush with the riser flange top (z = %.1f mm)" % base_shape.BoundBox.ZMax)
max_rot_vol = 0.0
for deg in (0, 90, 180, 270):
    rot_riser = arm.posed(riser_shape, "pan", deg, 0)
    max_rot_vol = max(max_rot_vol, base_shape.common(rot_riser).Volume)
check(max_rot_vol < 1e-3,
      "base pins seat into riser holes with zero interference in all four 90 deg orientations (%.4f mm3)" % max_rot_vol)
aligned_pins = 0
for sx in (-1, 1):
    for sy in (-1, 1):
        px, py = sx * arm.FLANGE_HOLE_XY, sy * arm.FLANGE_HOLE_XY
        pin_probe = arm.zcyl(arm.FLANGE_PIN_D / 2.0 - 0.05, arm.BASE_T + 0.5,
                             arm.BASE_T + arm.FLANGE_PIN_H - arm.FLANGE_PIN_CHAMFER - 0.1, px, py)
        hole_ring = arm.zcyl(arm.M3_CLEAR / 2.0 + 0.3, arm.BASE_T + 0.5,
                             arm.BASE_T + arm.FLANGE_T - 0.5, px, py)
        if (pin_probe.common(base_shape).Volume > 0.9 * pin_probe.Volume
                and pin_probe.common(riser_shape).Volume < 1e-4
                and hole_ring.common(riser_shape).Volume > 1.0):
            aligned_pins += 1
check(aligned_pins == 4, "all 4 base plug pins align concentrically inside the 4 riser flange holes (%d/4)" % aligned_pins)

print("RESULT: %s" % ("ALL CHECKS PASSED" if not failures else "%d FAILED" % len(failures)))
for failure in failures:
    print("  - " + failure)
