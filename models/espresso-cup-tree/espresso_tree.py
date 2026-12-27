"""Espresso cup tree, layout A: one ring of 6 cups around the saucer stack.

Built from the tea cup tree (3d/20261214 - tea cup tree/cup_tree.py), same joints:
22 AF octagon post, 22.8 AF sockets (fit coupon result), 21.7 AF post ends,
M3 heat-set inserts (4.0 x 6.5) in the post + M3x10 button-head screws.

USE coordinates: z up from the table, hub + tray centre at x=y=0, the S-post in the
XZ plane on the -x side. Cups hang on 6 hooks at 30, 90 ... 330 deg (post at 180).

Parts (3): tray with socket boss, S-post (printed flat), hub with 6 hooks (hooks down).
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from stl_export import export_part  # noqa: E402

# ---- dishes (measured letters as in the form) --------------------
CUP_RIM_D, CUP_BASE_D, CUP_H = 75.6, 50.3, 49.8      # A, B, C
HANDLE_GAP = 23.6                                     # G: handle inner to cup wall
SAUCER_D, STACK_H, N_CUPS = 126.5, 46.0, 6            # H, J, K

# ---- frame ----------------------------------------------------------------
POST_AF, COLLAR_AF = 22.0, 30.0
POST_END_AF, SOCKET_AF = 21.7, 22.8
INSERT_D, INSERT_DEPTH, SCREW_D = 4.0, 7.5, 3.4
C225 = math.cos(math.radians(22.5))

FLOOR_Z, RIM_Z = 2.4, 14.4                # lean tray: was 6 / 20
TRAY_IN_R = SAUCER_D / 2 + 3.25           # 66.5
TRAY_OUT_R = TRAY_IN_R + 2.4              # 68.9
BASE_R = TRAY_OUT_R - 1.0                 # small bevel under the rim (elephant foot)
SLOT_TURN = 38.0                          # floor openings turned so none reach the boss web
STACK_TOP = FLOOR_Z + STACK_H             # 52

BOSS_AF, BOSS_TOP, POCKET_FLOOR = 38.0, 34.0, 4.0
PX = -(TRAY_IN_R + BOSS_AF / 2)           # -85.5: boss inner face flush with the inner rim
ARC_R = -PX / 2                           # two quarter arcs make the S

HOOK_R = 95.0                             # saddle centre radius = cup centre radius
SADDLE_Z = 141.0                          # top of the saddle (handle rests here)
BAR_H, LIP_H = 8.0, 8.0                   # bar under the saddle, lip above it
HUB_Z = SADDLE_Z - BAR_H                  # 133, hub + hooks bottom face
D_HUB = 30.0                              # hub socket depth
S_ARC_Z = HUB_Z - 2 * ARC_R               # where the S leaves the vertical leg
S_START = POCKET_FLOOR                    # post bottom on the boss pocket floor
S_TOP = HUB_Z + D_HUB
HUB_TOP = S_TOP + 2.0                     # collar top before the cap chamfer
CAP = 3.0
Z_SCREW_B = 20.0                          # boss -> post insert
Z_SCREW_H = HUB_Z + D_HUB / 2             # hub -> post insert
POST_GAP = 80.0                           # wider gap between the two cups either side of the S-post
STEP = (360 - POST_GAP) / (N_CUPS - 1)    # 56 deg between the others
HOOK_ANGLES = tuple((180 + POST_GAP / 2 + STEP * k) % 360 for k in range(N_CUPS))


def oct_pts(af, cx=0.0, cy=0.0):
    r = af / 2 / C225
    return [(cx + r * math.cos(math.radians(22.5 + 45 * k)),
             cy + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


def oct_prism(af, z0, z1, cx=0.0, cy=0.0):
    return (cq.Workplane("XY").workplane(offset=z0)
            .polyline(oct_pts(af, cx, cy)).close().extrude(z1 - z0))


def oct_loft(af0, af1, z0, z1, cx=0.0, cy=0.0):
    return (cq.Workplane("XY").workplane(offset=z0)
            .polyline(oct_pts(af0, cx, cy)).close()
            .workplane(offset=z1 - z0)
            .polyline(oct_pts(af1, cx, cy)).close().loft())


def radial_hole(d, z, ang_deg, r_out, r_in, cx=0.0, cy=0.0):
    a = math.radians(ang_deg)
    u = cq.Vector(math.cos(a), math.sin(a), 0)
    start = cq.Vector(cx, cy, z) + u * r_in
    return cq.Workplane().add(cq.Solid.makeCylinder(d / 2, r_out - r_in, start, u))


def end_relief(z0, z1, cx=0.0, flat_deg=None):
    """Trim a post end from POST_AF to POST_END_AF, keeping the bed face (flat_deg) flush."""
    dx = dy = 0.0
    if flat_deg is not None:
        d = (POST_AF - POST_END_AF) / 2
        dx, dy = d * math.cos(math.radians(flat_deg)), d * math.sin(math.radians(flat_deg))
    return oct_prism(POST_AF + 4, z0, z1, cx).cut(oct_prism(POST_END_AF, z0 - 1, z1 + 1, cx + dx, dy))


SWIRL = 45.0          # deg the arm root is turned back from the saddle (pinwheel look)
KNOB_D = 10.0         # round knob at the tip (round in plan, chamfered top: no overhang)


def hook_arm(ang_deg):
    """Swirl arm , printed flat with the hub (hooks down).
    Curved part (10 tall) bows in plan from the collar to the saddle; straight saddle bar
    (8 tall) where the handle sits; round knob tip 16 tall stops the cup sliding off.
    Handle gap 23.6 > bar 8 + knob 8 above the saddle."""
    a = math.radians(-SWIRL)
    p0 = (12 * math.cos(a), 12 * math.sin(a))
    p2 = (HOOK_R - 9, 0.0)
    mid = (0.5 * (p0[0] + p2[0]) + 3, 0.5 * (p0[1] + p2[1]) - 12)   # bows to one side
    curve = (cq.Workplane("XY").workplane(offset=HUB_Z).moveTo(*p0)
             .threePointArc(mid, p2).offset2D(5, "arc").extrude(10))
    s0, s1 = HOOK_R - 12, HOOK_R + 7
    bar = cq.Workplane("XY").box(s1 - s0, 10, BAR_H, centered=(False, True, False)) \
        .translate((s0, 0, HUB_Z))
    try:
        bar = bar.edges("|X and >Z").fillet(1.5)
    except Exception as e:
        print("WARNING: bar fillet failed:", e)
    kx = s1 + KNOB_D / 2 - 1
    kh = BAR_H + LIP_H
    knob = (cq.Workplane("XY").workplane(offset=HUB_Z).center(kx, 0).circle(KNOB_D / 2)
            .extrude(kh - 1.5)).union(
        cq.Workplane().add(cq.Solid.makeCone(KNOB_D / 2, KNOB_D / 2 - 1.5, 1.5,
                                             cq.Vector(kx, 0, HUB_Z + kh - 1.5))))
    arm = curve.union(bar).union(knob)
    return arm.rotate((0, 0, 0), (0, 0, 1), ang_deg)


def make_tray():
    prof = [(0, 0), (BASE_R, 0), (TRAY_OUT_R, FLOOR_Z), (TRAY_OUT_R, RIM_Z),
            (TRAY_IN_R, RIM_Z), (TRAY_IN_R, FLOOR_Z), (0, FLOOR_Z)]
    tray = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
    try:
        tray = tray.faces(">Z").edges().fillet(0.8)
    except Exception as e:
        print("WARNING: rim fillet failed:", e)
    chamf = 2.0
    boss = (oct_prism(BOSS_AF, 0, BOSS_TOP - chamf, PX)
            .union(oct_loft(BOSS_AF, BOSS_AF - 2 * chamf, BOSS_TOP - chamf, BOSS_TOP, PX)))
    web = (cq.Workplane("XY").box(30, 26, FLOOR_Z, centered=(False, True, False))
           .translate((PX + 8, 0, 0)))               # fills the wedge under the rim bevel
    tray = tray.union(boss).union(web)
    for k in range(6):                               # 6 swirl openings in the floor
        a = SLOT_TURN + 60 * k
        pt = lambda d, r: (r * math.cos(math.radians(a + d)), r * math.sin(math.radians(a + d)))
        tray = tray.cut(cq.Workplane("XY").workplane(offset=-1).moveTo(*pt(8, 24))
                        .threePointArc(pt(30, 40), pt(52, 55)).offset2D(7, "arc")
                        .extrude(FLOOR_Z + 2))
    tray = tray.cut(oct_prism(SOCKET_AF, POCKET_FLOOR, BOSS_TOP + 1, PX))
    tray = tray.cut(oct_loft(SOCKET_AF + 0.8, SOCKET_AF, BOSS_TOP - 0.39, BOSS_TOP + 0.01, PX))
    tray = tray.cut(radial_hole(SCREW_D, Z_SCREW_B, 90, BOSS_AF / 2 + 2, SOCKET_AF / 2 - 1, PX))
    return tray


def make_s_post():
    V = cq.Vector
    c1, c2 = (PX + ARC_R, S_ARC_Z), (PX + ARC_R, S_ARC_Z + 2 * ARC_R)
    k = ARC_R * math.sqrt(0.5)
    edges = [
        cq.Edge.makeLine(V(PX, 0, S_START), V(PX, 0, S_ARC_Z)),
        cq.Edge.makeThreePointArc(V(PX, 0, S_ARC_Z), V(c1[0] - k, 0, c1[1] + k),
                                  V(c1[0], 0, c1[1] + ARC_R)),
        cq.Edge.makeThreePointArc(V(c2[0], 0, c2[1] - ARC_R), V(c2[0] + k, 0, c2[1] - k),
                                  V(0, 0, c2[1])),
        cq.Edge.makeLine(V(0, 0, c2[1]), V(0, 0, S_TOP)),
    ]
    path = cq.Wire.assembleEdges(edges)
    prof = cq.Wire.makePolygon([V(x, y, S_START) for x, y in oct_pts(POST_AF, PX)], close=True)
    s = cq.Workplane().add(cq.Solid.sweep(prof, [], path, True, False))
    # ends inside sockets trimmed; -y face lies on the bed, keep it flush (riser lesson)
    s = (s.cut(end_relief(S_START - 1, BOSS_TOP - 0.5, PX, flat_deg=270))
          .cut(end_relief(HUB_Z + 0.5, S_TOP + 1, flat_deg=270)))
    for cx, z in ((PX, Z_SCREW_B), (0.0, Z_SCREW_H)):     # insert holes on +y (print top)
        s = s.cut(radial_hole(INSERT_D, z, 90, POST_AF / 2 + 1, POST_AF / 2 - INSERT_DEPTH, cx))
    return s


def make_hub():
    hub = (oct_prism(COLLAR_AF, HUB_Z, HUB_TOP)
           .union(oct_loft(COLLAR_AF, COLLAR_AF - 2 * CAP, HUB_TOP, HUB_TOP + CAP)))
    for a in HOOK_ANGLES:
        hub = hub.union(hook_arm(a))
    hub = hub.cut(oct_prism(SOCKET_AF, HUB_Z - 1, HUB_Z + D_HUB))
    hub = hub.cut(oct_loft(SOCKET_AF + 1.2, SOCKET_AF, HUB_Z - 0.01, HUB_Z + 0.6))  # bed lead-in
    hub = hub.cut(radial_hole(SCREW_D, Z_SCREW_H, 90, COLLAR_AF / 2 + 2, SOCKET_AF / 2 - 1))
    return hub


def on_bed(part, rot_x=0, rot_z=0):
    if rot_z:
        part = part.rotate((0, 0, 0), (0, 0, 1), rot_z)
    if rot_x:
        part = part.rotate((0, 0, 0), (1, 0, 0), rot_x)
    bb = part.val().BoundingBox()
    return part.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


PARTS = {   # name: (builder, rot_x, rot_z) for printing
    "hub": (make_hub, 0, 22),        # hooks down; 22 deg: fits the bed and keeps clear of the Y8 purge line
    "s_post": (make_s_post, 90, 0),  # flat, +y (insert holes) up
    "tray": (make_tray, 0, 90),      # boss at the front centre, like the tea tray
}
NUM = {"hub": "01", "s_post": "02", "tray": "03"}   # print order; hub first = handle test


def fname(name):
    return f"{NUM[name]}_{name}"


if __name__ == "__main__":
    built = {}
    for name, (fn, rx, rz) in PARTS.items():
        part = fn()
        built[name] = part
        export_part(on_bed(part, rx, rz), HERE / fname(name))
    asm = built["tray"].union(built["s_post"]).union(built["hub"])
    bb = asm.val().BoundingBox()
    print(f"assembled: x {bb.xmin:.1f}..{bb.xmax:.1f}  y {bb.ymin:.1f}..{bb.ymax:.1f}  "
          f"height {bb.zmax:.1f} mm ({bb.zmax / 25.4:.1f} in)")
