"""Tea cup tree for a set of 8 cups + saucers (9 oz).

Model is built in USE coordinates (z up from the table, tray centre at x=y=0,
the S-post lies in the XZ plane on the -x side). Exports are re-oriented for printing.

Parts: tray (with pillar), S-post, hub_lower (4 hooks + sleeve), hub_upper (4 hooks + ball).
Joints: 22 AF octagon post into a 23 AF socket in a 30 AF collar, M3 heat-set insert
(4.0 x 6.5) in the post + M3x10 button-head screw through the collar wall.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from stl_export import export_part  # noqa: E402

# ---- dishes ---------------------------------------------------------------
SAUCER_D, STACK_H = 158.8, 64.5          # 8 saucers stacked (measured A)
CUP_D, CUP_L = 82.6, 69.9
HANDLE_GAP = 33.5                        # handle inner top to cup body (measured C)

# ---- frame ----------------------------------------------------------------
POST_AF, COLLAR_AF = 22.0, 30.0
POST_END_AF = 21.7      # post ends inside sockets: 0.15/side less, room for fuzzy skin
SOCKET_AF = 22.8        # 0.55/side to the post end (~0.4 at fuzzy-skin peaks); see fit coupon
FLOOR_Z, RIM_Z, TRAY_IN_R, TRAY_OUT_R, BASE_R = 13.0, 28.0, 83.0, 86.0, 75.0
PX = -98.0                               # pillar / S-post lower leg x (flush with inner rim)
ARC_R = -PX / 2                          # two quarter arcs make the S
PILLAR_TOP = 70.0                        # pillar top = where the S starts to bend (v3: -25 to fit a cabinet)
D_PILLAR, D_HUB = 40.0, 35.0             # socket depths
S_START = PILLAR_TOP - D_PILLAR          # 55, S bottom end on the socket floor
S_ARC_Z = PILLAR_TOP
HUB_L_Z, HUB_U_Z = 205.0, 316.0          # bottom faces of the hook rings (v3: was 230/341; both -25 to fit a cabinet; riser length unchanged)
S_TOP = HUB_L_Z + D_HUB                  # 265
SLEEVE_TOP = HUB_U_Z + D_HUB             # 376
HOOK_R = 100.0                           # saddle centre radius (both rings)
INSERT_D, INSERT_DEPTH, SCREW_D = 4.0, 7.5, 3.4
Z_SCREW_P, Z_SCREW_L, Z_SCREW_U = PILLAR_TOP - 20, HUB_L_Z + D_HUB / 2, HUB_U_Z + D_HUB / 2

C225 = math.cos(math.radians(22.5))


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
    """Cylinder along the horizontal direction ang_deg from r_in to r_out (from cx, cy)."""
    a = math.radians(ang_deg)
    u = cq.Vector(math.cos(a), math.sin(a), 0)
    start = cq.Vector(cx, cy, z) + u * r_in
    return cq.Workplane().add(cq.Solid.makeCylinder(d / 2, r_out - r_in, start, u))


def socket(z0, depth, cx=0.0, cy=0.0, bed_face=False):
    """Socket upward from z0, flat ceiling; lead-in chamfer if it opens on the bed."""
    s = oct_prism(SOCKET_AF, z0 - 1, z0 + depth, cx, cy)
    if bed_face:
        s = s.union(oct_loft(SOCKET_AF + 1.2, SOCKET_AF, z0 - 0.01, z0 + 0.6, cx, cy))
    return s


def hook_arm(z0, ang_deg):
    """Arm printed flat: top slopes down outward so the handle settles in the saddle."""
    r0, s0, s1, tip0, tip1 = 13.0, HOOK_R - 9, HOOK_R + 9, HOOK_R + 9, HOOK_R + 16
    pts = [(r0, 0), (tip1, 0), (tip1, 22), (tip1 - 2, 25), (tip0 + 2, 25), (tip0, 22),
           (tip0, 10), (s0, 10), (r0, 14)]
    arm = (cq.Workplane("XZ").polyline([(x, z0 + z) for x, z in pts]).close()
           .extrude(5, both=True))
    try:
        arm = arm.edges("|Y").fillet(1.5)
    except Exception as e:
        print("WARNING: hook fillet failed:", e)
    return arm.rotate((0, 0, 0), (0, 0, 1), ang_deg)


# ---- tray + separate pillar (v2) ----------------------------------
# v1 had the pillar printed upright as part of the tray; it split across the layers at the
# rim top (28 mm). v2: the pillar is its own part printed lying flat (layers along it) and
# sits in a 32 mm pocket in a boss on the tray rim; the boss only takes contact pressure.
TRAY_CX = 6.0                    # saucer tray centre moved +x so the boss clears the saucers
BOSS_AF, BOSS_TOP = 42.0, 36.0
POCKET_FLOOR = 4.0
PILLAR_AF, PILLAR_END_AF, POCKET_AF = 30.0, 29.7, 30.8   # 0.55/side, as the fit coupon
Z_SCREW_B = 20.0                 # boss screw into the pillar insert


def make_tray():
    prof = [(0, 0), (BASE_R, 0), (TRAY_OUT_R, TRAY_OUT_R - BASE_R),
            (TRAY_OUT_R, RIM_Z), (TRAY_IN_R, RIM_Z), (TRAY_IN_R, FLOOR_Z), (0, FLOOR_Z)]
    tray = (cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0))
            .translate((TRAY_CX, 0, 0)))
    try:
        tray = tray.faces(">Z").edges().fillet(1.2)
    except Exception as e:
        print("WARNING: rim fillet failed:", e)
    chamf = 2.0                                      # 45 deg bevel round the boss top
    boss = (oct_prism(BOSS_AF, 0, BOSS_TOP - chamf, PX)
            .union(oct_loft(BOSS_AF, BOSS_AF - 2 * chamf, BOSS_TOP - chamf, BOSS_TOP, PX)))
    web = (cq.Workplane("XY").box(40, 30, FLOOR_Z, centered=(False, True, False))
           .translate((PX + 10, 0, 0)))              # fills the slot under the rim chamfer
    tray = tray.union(boss).union(web)
    tray = tray.cut(oct_prism(POCKET_AF, POCKET_FLOOR, BOSS_TOP + 1, PX))
    tray = tray.cut(oct_loft(POCKET_AF + 0.8, POCKET_AF, BOSS_TOP - 0.39, BOSS_TOP + 0.01, PX))
    tray = tray.cut(radial_hole(SCREW_D, Z_SCREW_B, 90, BOSS_AF / 2 + 2, POCKET_AF / 2 - 1, PX))
    return tray


def make_pillar():
    """Printed lying flat (+y up). Bottom end in the tray pocket, S-post in its top socket."""
    p = oct_prism(PILLAR_AF, POCKET_FLOOR, PILLAR_TOP, PX)
    p = p.cut(oct_prism(PILLAR_AF + 6, POCKET_FLOOR - 1, BOSS_TOP + 0.5, PX)
              .cut(oct_prism(PILLAR_END_AF, POCKET_FLOOR - 2, BOSS_TOP + 1, PX,
                         -(PILLAR_AF - PILLAR_END_AF) / 2)))   # bed face (-y) stays flush
    p = p.cut(oct_prism(SOCKET_AF, S_START, PILLAR_TOP + 1, PX))
    p = p.cut(oct_prism(SOCKET_AF, S_START, PILLAR_TOP + 1, PX, 0.3))   # bridge sag room
    p = p.cut(oct_loft(SOCKET_AF + 1.2, SOCKET_AF, PILLAR_TOP - 0.59, PILLAR_TOP + 0.01, PX))
    p = p.cut(radial_hole(SCREW_D, Z_SCREW_P, 90, PILLAR_AF / 2 + 2, SOCKET_AF / 2 - 1, PX))
    p = p.cut(radial_hole(INSERT_D, Z_SCREW_B, 90, PILLAR_END_AF / 2 + 1,
                          PILLAR_END_AF / 2 - INSERT_DEPTH, PX))
    return p


def end_relief(z0, z1, cx=0.0, flat_deg=None):
    """Shell that trims a post end from POST_AF down to POST_END_AF.
    flat_deg: keep the face pointing that way flush (the face that lies on the bed),
    so a flat-printed post end doesn't start 0.15 mm in the air (riser fail)."""
    dx = dy = 0.0
    if flat_deg is not None:
        d = (POST_AF - POST_END_AF) / 2
        dx, dy = d * math.cos(math.radians(flat_deg)), d * math.sin(math.radians(flat_deg))
    return oct_prism(POST_AF + 4, z0, z1, cx).cut(oct_prism(POST_END_AF, z0 - 1, z1 + 1, cx + dx, dy))


# ---- S-post ---------------------------------------------------------------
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
    solid = cq.Solid.sweep(prof, [], path, True, False)
    s = cq.Workplane().add(solid)
    s = (s.cut(end_relief(S_START - 1, PILLAR_TOP - 0.5, PX, flat_deg=270))
          .cut(end_relief(HUB_L_Z + 0.5, S_TOP + 1, flat_deg=270)))
    # insert holes on the +y face (print top)
    for cx, z in ((PX, Z_SCREW_P), (0.0, Z_SCREW_L)):
        s = s.cut(radial_hole(INSERT_D, z, 90, POST_AF / 2 + 1, POST_AF / 2 - INSERT_DEPTH, cx))
    return s


# ---- hubs -----------------------------------------------------------------
RISER_SOCKET = 25.0                       # lower hub top socket depth (riser)
HUB_L_TOP = HUB_L_Z + D_HUB + 2 + RISER_SOCKET   # 292, collar top
RISER_Z0 = HUB_L_Z + D_HUB + 2                   # 267, riser bottom (socket floor)
Z_SCREW_R = RISER_Z0 + RISER_SOCKET / 2          # 279.5, lower hub -> riser (45 deg)


def make_hub_lower():
    """v2: no upright sleeve (same weakness as the split pillar). A 30 AF collar with the
    S-post socket below and the riser socket above; the riser prints flat."""
    z0 = HUB_L_Z
    hub = (oct_prism(COLLAR_AF, z0, HUB_L_TOP - 2)
           .union(oct_loft(COLLAR_AF, COLLAR_AF - 4, HUB_L_TOP - 2, HUB_L_TOP)))
    for a in (45, 135, 225, 315):
        hub = hub.union(hook_arm(z0, a))
    hub = hub.cut(socket(z0, D_HUB, bed_face=True))
    hub = hub.cut(oct_prism(SOCKET_AF, RISER_Z0, HUB_L_TOP + 1))
    hub = hub.cut(oct_loft(SOCKET_AF + 0.8, SOCKET_AF, HUB_L_TOP - 0.39, HUB_L_TOP + 0.01))
    hub = hub.cut(radial_hole(SCREW_D, Z_SCREW_L, 90, COLLAR_AF / 2 + 2, SOCKET_AF / 2 - 1))
    hub = hub.cut(radial_hole(SCREW_D, Z_SCREW_R, 45, COLLAR_AF / 2 + 2, SOCKET_AF / 2 - 1))
    return hub


def make_riser():
    """22 AF rod between the hubs, printed LYING FLAT on a face with the 45 deg face up
    (both insert holes face 45 deg, so both print vertical)."""
    r = oct_prism(POST_AF, RISER_Z0, SLEEVE_TOP)
    # bed face = 225 deg (45 deg face up): keep it flush so the ends sit on the bed
    r = (r.cut(end_relief(RISER_Z0 - 1, HUB_L_TOP + 0.5, flat_deg=225))
          .cut(end_relief(HUB_U_Z + 0.5, SLEEVE_TOP + 1, flat_deg=225)))
    for z in (Z_SCREW_R, Z_SCREW_U):
        r = r.cut(radial_hole(INSERT_D, z, 45, POST_AF / 2 + 1, POST_END_AF / 2 - INSERT_DEPTH))
    return r


def make_hub_upper():
    z0, zc = HUB_U_Z, HUB_U_Z + D_HUB + 2
    # v3: flat chamfered cap, no ball finial (cabinet height)
    hub = (oct_prism(COLLAR_AF, z0, zc)
           .union(oct_loft(COLLAR_AF, COLLAR_AF - 6, zc, zc + 3)))
    for a in (0, 90, 180, 270):
        hub = hub.union(hook_arm(z0, a))
    hub = hub.cut(socket(z0, D_HUB, bed_face=True))
    hub = hub.cut(radial_hole(SCREW_D, Z_SCREW_U, 45, COLLAR_AF / 2 + 2, SOCKET_AF / 2 - 1))
    return hub


def make_fit_coupon():
    """Quick fit test: post stub (print flat, fuzzy skin on) + 3 short collars with
    22.6 / 22.8 / 23.0 sockets (1/2/3 notches). Sockets open on the bed like the hubs'."""
    depth, h = 12.0, 14.0
    stub = (oct_prism(POST_AF, 0, 26).cut(end_relief(12, 27))
            .rotate((0, 0, 0), (1, 0, 0), 90).translate((0, 50, POST_AF / 2)))
    stub = stub.translate((0, 0, -stub.val().BoundingBox().zmin))
    block = cq.Workplane()
    for i, af in enumerate((22.6, 22.8, 23.0)):
        x = (i - 1) * 34
        c = oct_prism(COLLAR_AF, 0, h, x).cut(oct_prism(af, -1, depth, x))
        c = c.cut(oct_loft(af + 1.2, af, -0.01, 0.6, x))
        for n in range(i + 1):                       # notches on the top edge
            c = c.cut(cq.Workplane().box(2, 3, 3).translate((x - 4 + 4 * n, -COLLAR_AF / 2, h - 1.5)))
        block = c if i == 0 else block.union(c)
    return block.union(stub)


def on_bed(part, rot_x=0, rot_z=0):
    if rot_z:
        part = part.rotate((0, 0, 0), (0, 0, 1), rot_z)
    if rot_x:
        part = part.rotate((0, 0, 0), (1, 0, 0), rot_x)
    bb = part.val().BoundingBox()
    return part.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


PARTS = {
    "tray": (make_tray, 0, 90),        # boss at the FRONT centre 
    "pillar": (make_pillar, 90, 0),     # lies flat, +y face up (screw/insert holes vertical)
    "riser": (make_riser, 90, 45),      # lies flat, 45 deg face up (insert holes vertical)
    "s_post": (make_s_post, 90, 0),        # lies flat, +y face up (insert holes vertical)
    "hub_lower": (make_hub_lower, 0, 0),   # hooks down on the bed
    "hub_upper": (make_hub_upper, 0, 45),  # turned 45 deg to fit the bed
}
ASSEMBLED = ("tray", "pillar", "s_post", "hub_lower", "riser", "hub_upper")
# print order -> file prefix 
NUM = {"fit_coupon": "00", "tray": "01", "pillar": "02", "s_post": "03", "hub_lower": "04", "riser": "05", "hub_upper": "06"}


def fname(name):
    return f"{NUM[name]}_{name}"

if __name__ == "__main__":
    built = {}
    for name, (fn, rx, rz) in PARTS.items():
        part = fn()
        built[name] = part
        cq.exporters.export(part, str(HERE / f"assembly_{fname(name)}.step"))   # use position
        export_part(on_bed(part, rx, rz), HERE / fname(name))
    export_part(make_fit_coupon(), HERE / fname("fit_coupon"))
    asm = built["tray"]
    for n in ("pillar", "s_post", "hub_lower", "riser", "hub_upper"):
        asm = asm.union(built[n])
    bb = asm.val().BoundingBox()
    print(f"assembled: x {bb.xmin:.1f}..{bb.xmax:.1f}  y {bb.ymin:.1f}..{bb.ymax:.1f}  "
          f"height {bb.zmax:.1f} mm")
