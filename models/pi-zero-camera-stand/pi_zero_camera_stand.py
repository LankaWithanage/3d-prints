"""Pi Zero camera desk stand.

Pi Zero W + OV5647 camera board in ONE head on the ESP32-CAM stand's ball joint, post and base.
Lens about 20 cm above the desk.

Standard sizes (no measuring needed):
  Pi Zero W 65 x 30, holes M2.5 (2.75) at 3.5 from the edges (58 x 23 apart), header soldered
  (pins ~8.5 above the board), micro-SD sticks ~2.5 past the SD end, ports on one long edge:
  mini-HDMI 12.4 / USB 41.4 / PWR 54 from the SD end.
  Camera board 25 x 24 x ~1 PCB, lens module 8.5 square ~5 tall, ribbon socket on one 25 mm edge.
  Orange ribbon ~130 mm (twice the Pi length).

Layout (head coords: front face y=0, back +y, bottom z=0, x centred):
  camera board stands upright behind the front wall, ribbon socket at the TOP (image flipped 180
  in software), held in two side grooves (no screws, so clone hole positions don't matter);
  Pi lies flat behind it on pegs, camera connector forward, SD end at the back (slot in the back
  wall); the ribbon drops down the gap between them and the slack folds over the Pi. Ports face -x.

Parts (print order):
  01 head   02 lid   03 slider   04 cup   05 ball stud   06 post   07 base
Hardware: M2 inserts x2 + M2x6 x2 (lid); M2.5 inserts x3 + M2.5x6 x2 + M2.5x10 x1 (cup), as ESP32-CAM stand.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "esp32-cam-desk-stand"))
from stl_export import export_part  # noqa: E402
import esp32cam_stand as rs  # noqa: E402  (ball stud, cup, post, base reused as-is)

NUM = {"head": 1, "lid": 2, "slider": 3, "cup": 4, "ball_stud": 5, "post": 6, "base": 7}


def fname(key: str) -> Path:
    return HERE / f"{NUM[key]:02d}_{key}"


# ---------------- standard parts ----------------
PI_L, PI_W, PI_T = 65.0, 30.0, 1.4
PI_HOLE_IN, PI_HOLE_D = 3.5, 2.75
HDR_TOP = 8.5                       # header pins above the board top
SD_OUT = 2.5
PORTS = {"hdmi": (12.4, 11.6), "usb": (41.4, 8.0), "pwr": (54.0, 8.0)}   # centre from the SD end, width
PORT_OVER, PORT_H = 1.0, 3.4         # connectors overhang the board edge
CAMB_W, CAMB_H, CAMB_T = 25.0, 24.0, 1.0
CAM_MOD, CAM_MOD_H = 8.5, 5.0
LENS_FROM_EDGE = 12.0               # lens centred on the 24 mm board 
RIBBON = 130.0

# ---------------- head ----------------
CLR = 0.4
FRONT, WALL, FLOOR, LID_T = 3.0, 2.0, 3.0, 2.0
SL_TRACK_D = 1.8
CAM_GAP = 1.0                                  # v2: lens block rubbed the front wall at 0.3
Y_CAMF = FRONT + CAM_GAP + CAM_MOD_H               # camera PCB front face: lens module stays behind the front wall,
                                               # so the board slides straight down its grooves
Y_CAMB = Y_CAMF + CAMB_T
SLOT_T = CAMB_T + 1.0                          # PCB groove; v2: 0.6 was very tight to slide in
SLOT_CLR = 0.7                                 # v2: groove width clearance a side (was CLR 0.4)
RIB_GAP = 12.0                                 # ribbon: ~10 mm black stiffener goes straight into the Pi connector
Y_PI0 = Y_CAMB + 2.0 + RIB_GAP                 # Pi camera-connector edge (faces the camera)
Y_PI1 = Y_PI0 + PI_L                           # Pi SD end (SD reachable through the back wall)
PORT_SIDE = 1.4                                # extra room on the port side: connectors overhang the board
IN_W = PI_W + 2 * CLR + PORT_SIDE
PI_X = PORT_SIDE / 2                           # Pi centre shifted toward the header side
HW = IN_W + 2 * WALL
Y_IN0, Y_IN1 = FRONT, Y_PI1 + SD_OUT + 0.6
HL = Y_IN1 + WALL
STANDOFF = 3.0
Z_PI = FLOOR + STANDOFF                        # Pi underside
Z_CAM0 = FLOOR                                 # camera board bottom edge sits on the floor
CAM_Z = Z_CAM0 + LENS_FROM_EDGE                # lens centre height
IN_H = CAMB_H + 7.0                            # ribbon stiffener leaves the camera socket straight up
HB = FLOOR + IN_H
CUP_Y = (Y_PI0 + Y_PI1) / 2
LENS_Z = 200.0

ribbon_path = (HB - 1 - (Z_CAM0 + CAMB_H)) + (Y_PI0 - 10 - Y_CAMB) + (HB - 1 - (Z_PI + PI_T + 1)) + 10 + 2 * math.pi * 1.5
assert ribbon_path < RIBBON - 5, f"ribbon too short ({ribbon_path:.0f}/{RIBBON})"
assert Z_PI + PI_T + HDR_TOP + 2 < HB, "header pins hit the lid"

# slider track on the front face (same as ESP32-CAM stand)
TRACK_Z0, TRACK_Z1 = CAM_Z - 7, CAM_Z + 7
TRACK_X0, TRACK_X1 = -5.6, HW / 2 + 1
LENS_R = 4.5                                   # v1 only
LENS_HOLE_D = 20.0                              # v2: round lens hole 
LENS_IN_R = 4.0                                # at the inner face (lens ~6 mm across, 65 deg diagonal view)
SL_CLR, SL_T, SL_LEN = 0.25, 1.6, 11.0

HEAD_BOTTOM = LENS_Z - CAM_Z
BALL_Z = HEAD_BOTTOM - (rs.CUP_H - rs.CUP_BALL_Z)
POST_TOP = BALL_Z - rs.STUD_BALL_C
POST_L = POST_TOP - rs.POST_BOT

M2_INS = rs.M2_INS
PORT_WIN_H = 9.0
BOSS_Y = Y_PI0 - 3.6                           # lid bosses in the ribbon gap, clear of the Pi edge
HEX_D, HEX_WEB = 7.0, 1.6


def pi_holes():
    for xp in (PI_HOLE_IN, PI_L - PI_HOLE_IN):
        for yp in (PI_HOLE_IN, PI_W - PI_HOLE_IN):
            yield (PI_X + yp - PI_W / 2, py(xp))


def py(xp: float) -> float:
    """head y of a point xp from the Pi's SD end (SD end at the back). Port edge on -x, header on +x."""
    return Y_PI1 - xp


def hex_wall(y0, y1, z0, z1, keep_out=()) -> cq.Workplane:
    r = HEX_D / 2
    flats = HEX_D * math.cos(math.radians(30))
    pz, py = flats + HEX_WEB, 1.5 * r + HEX_WEB * math.cos(math.radians(30))
    pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    ncol = int((y1 - y0 - HEX_D) // py) + 1
    yc = (y0 + y1) / 2 - (ncol - 1) * py / 2
    cut = None
    for c in range(ncol):
        zc = z0 + flats / 2 + (pz / 2 if c % 2 else 0)
        while zc + flats / 2 <= z1 + 1e-6:
            if not any(a - r - 1 < yc < b + r + 1 and lo - flats / 2 - 1 < zc < hi + flats / 2 + 1
                       for a, b, lo, hi in keep_out):
                h = (cq.Workplane("YZ").workplane(offset=-HW / 2 - 1)
                     .polyline([(yc + dy, zc + dz) for dy, dz in pts]).close().extrude(HW + 2))
                cut = h if cut is None else cut.union(h)
            zc += pz
        yc += py
    return cut


def port_notches():
    """(y0, y1, z0) of the -x wall windows for the plugs (closed above, wall stays one piece)."""
    z0 = Z_PI + PI_T - 2.5                       # plug overmold reaches ~2.5 below the connector
    h = PORTS["hdmi"]
    yield py(h[0] + h[1] / 2 + 1.0), py(h[0] - h[1] / 2 - 1.0), z0
    u, w = PORTS["usb"], PORTS["pwr"]
    yield py(w[0] + 6.0), py(u[0] - 6.0), z0     # micro-USB plugs ~10.5 wide, merged opening


def head_body() -> cq.Workplane:
    b = (cq.Workplane("XY").box(HW, HL, HB, centered=(True, False, False))
         .edges("|Z").fillet(3.0).faces("<Z").edges().chamfer(0.6))
    b = b.cut(cq.Workplane("XY").box(IN_W, Y_IN1 - Y_IN0, IN_H + 1, centered=(True, False, False))
              .translate((0, Y_IN0, FLOOR)))
    # camera grooves: rails from each side wall with a slot for the PCB edge
    rail_w = IN_W / 2 - (CAMB_W / 2 - 1.5)               # rail reaches 1.5 over the PCB edge
    rail_len = Y_CAMF - 0.3 + SLOT_T + 1.6 - Y_IN0
    for sx in (-1, 1):
        xc = sx * (IN_W / 2 - rail_w / 2 + 0.01)
        b = b.union(cq.Workplane("XY").box(rail_w, rail_len, CAMB_H + 1, centered=(True, False, False))
                    .translate((xc, Y_IN0, FLOOR)))
    slot = (cq.Workplane("XY").box(CAMB_W + 2 * SLOT_CLR, SLOT_T, 40, centered=(True, False, False))
            .translate((0, Y_CAMF - 0.3, FLOOR)))
    b = b.cut(slot)
    # space in front of the PCB between the rails (lens module side)
    b = b.cut(cq.Workplane("XY").box(CAMB_W - 3.0, Y_CAMF - 0.3 - Y_IN0 + 0.01, 40, centered=(True, False, False))
              .translate((0, Y_IN0, FLOOR)))
    # v2 lens hole: one round hole the size of the old slider recess (slider track dropped)
    b = b.cut(cq.Workplane("XZ").center(0, CAM_Z).circle(LENS_HOLE_D / 2).extrude(-(FRONT + 1)).translate((0, -0.5, 0)))
    # Pi standoffs with locating pegs
    for x, y in pi_holes():
        b = b.union(cq.Workplane("XY").center(x, y).circle(3.0).extrude(STANDOFF).translate((0, 0, FLOOR)))
        b = b.union(cq.Workplane("XY").center(x, y).circle(PI_HOLE_D / 2 - 0.25).extrude(PI_T + 1.0)
                    .faces(">Z").edges().chamfer(0.4).translate((0, 0, Z_PI)))
    # lid screw bosses in the front gap corners (ribbon passes between them)
    for sx in (-1, 1):
        bx, by = sx * (IN_W / 2 - 2.6), BOSS_Y
        boss = cq.Workplane("XY").center(bx, by).circle(3.0).extrude(IN_H).translate((0, 0, FLOOR))
        b = b.union(boss).cut(cq.Workplane("XY").center(bx, by).circle(M2_INS[0] / 2)
                              .extrude(M2_INS[1] + 0.5).translate((0, 0, HB - M2_INS[1])))
    # back groove for the lid tab, SD card slot
    b = b.cut(cq.Workplane("XY").box(14.4, 1.2, 1.5, centered=(True, False, False)).translate((0, Y_IN1, HB - 2.7)))
    b = b.cut(cq.Workplane("XY").box(16.0, WALL + 2, 5.0, centered=(True, False, False)).translate((0, Y_IN1 - 1, Z_PI + PI_T - 1.0)))
    # port notches on +x (to the rim; the lid closes the top) and vents
    keep = []
    for y0, y1, z0 in port_notches():
        b = b.cut(cq.Workplane("XY").box(10, y1 - y0, PORT_WIN_H, centered=(True, False, False)).translate((-(HW / 2 - 1), y0, z0)))
        keep.append((y0, y1, z0, z0 + PORT_WIN_H))
    hx = hex_wall(Y_PI0 + 2, Y_PI1 - 2, FLOOR + 2.0, HB - 2.5, keep_out=keep)
    b = b.cut(hx.cut(cq.Workplane("XY").box(IN_W - 0.02, HL, HB * 2, centered=(True, False, True))))
    # cup screws from inside, heads below the Pi
    for sx in (-1, 1):
        b = b.cut(cq.Workplane("XY").center(sx * rs.CUP_INS_R, CUP_Y).circle(1.45).extrude(FLOOR + 1).translate((0, 0, -0.5)))
        b = b.cut(cq.Workplane("XY").center(sx * rs.CUP_INS_R, CUP_Y).circle(2.6).extrude(3).translate((0, 0, 1.3)))
    return b


def lid() -> cq.Workplane:
    l = (cq.Workplane("XY").box(HW, HL, LID_T, centered=(True, False, False))
         .edges("|Z").fillet(3.0).faces(">Z").edges().fillet(0.8).translate((0, 0, HB)))
    for sx in (-1, 1):
        bx, by = sx * (IN_W / 2 - 2.6), BOSS_Y
        l = l.cut(cq.Workplane("XY").center(bx, by).circle(1.2).extrude(5).translate((0, 0, HB - 1)))
        l = l.cut(cq.Workplane("XY").center(bx, by).circle(2.1).extrude(2).translate((0, 0, HB + LID_T - 1.1)))
    stem = cq.Workplane("XY").box(14, 1.0, 2.6, centered=(True, False, False)).translate((0, Y_IN1 - 1.0, HB - 2.6))
    tab = cq.Workplane("XY").box(14, 1.0, 1.1, centered=(True, False, False)).translate((0, Y_IN1 - 0.01, HB - 2.5))
    l = l.union(stem).union(tab)
    # presses the camera board down into its grooves (edges only, clear of the ribbon socket)
    for sx in (-1, 1):
        l = l.union(cq.Workplane("XY").box(1.5, SLOT_T - 0.2, HB - (Z_CAM0 + CAMB_H) - 0.3, centered=(True, False, False))
                    .translate((sx * (CAMB_W / 2 - 0.5), Y_CAMF - 0.2, Z_CAM0 + CAMB_H + 0.3)))
    # holds the Pi down on its long edges (port side ribs stop short of the ports; header side clear of pins)
    hold_z = Z_PI + PI_T + 0.3
    for x in (PI_X + PI_W / 2 - 0.8, PI_X - PI_W / 2 + 0.8):
        l = l.union(cq.Workplane("XY").box(1.4, 5.5, HB - hold_z, centered=(True, False, False))
                    .translate((x, Y_PI0 + 0.5, hold_z)))
    for i in range(6):
        l = l.cut(cq.Workplane("XY").box(1.6, 26, 4, centered=(True, False, False))
                  .translate((-10 + 4 * i, Y_PI0 + 20, HB - 1)))
    return l


def slider() -> cq.Workplane:
    yb, yf = SL_TRACK_D - 0.05, SL_TRACK_D - 0.05 - SL_T
    zb0, zb1 = TRACK_Z0 - SL_TRACK_D + SL_CLR, TRACK_Z1 + SL_TRACK_D - SL_CLR
    prof = [(yb, zb0), (yb, zb1), (yf, zb1 - SL_T), (yf, zb0 + SL_T)]
    s = cq.Workplane("YZ").workplane(offset=-SL_LEN / 2).polyline(prof).close().extrude(SL_LEN)
    for i in (-1, 0, 1):
        s = s.union(cq.Workplane("XY").box(1.0, 0.7, 8, centered=(True, False, True)).translate((i * 3.0, yf - 0.7, CAM_Z)))
    return s


def post() -> cq.Workplane:
    """Post profile at Pi stand length, but FLAT on the bed for its whole length (v2).
    v1 slimmed the bottom end 0.25 on every side, so that end floated 0.25 above the bed and its first
    layers printed in air (ruined end). Now the slim octagon is shifted -y: the bed face (+y, groove side)
    stays flush, the top (-y) takes 0.5, the sides 0.25 as before, so the fit in the base socket is unchanged."""
    rs.POST_L = POST_L
    p = rs.octagon(rs.POST_AF, POST_L)
    p = p.cut(rs.octagon(rs.SPIG_AF + 2 * rs.SOCK_CLR, rs.STUD_SPIG + 0.5)
              .translate((0, 0, POST_L - rs.STUD_SPIG - 0.5 + 0.01)))
    slim = rs.octagon(rs.POST_AF - 0.5, rs.BOSS_SOCK).translate((0, -0.25, 0))   # +y (groove side) is the BED face
    p = p.cut(rs.octagon(rs.POST_AF + 4, rs.BOSS_SOCK).cut(slim))
    g_len = POST_L - 16 - 3
    groove = cq.Workplane("XY").box(rs.GROOVE_W, rs.GROOVE_D + 1, g_len, centered=(True, False, False)) \
        .translate((0, rs.POST_AF / 2 - rs.GROOVE_D, 3))
    lips = cq.Workplane("XY").box(rs.GROOVE_W, 0.6, g_len, centered=(True, False, False)) \
        .translate((0, rs.POST_AF / 2 - 0.6, 3))
    p = p.cut(groove).union(lips).cut(
        cq.Workplane("XY").box(rs.GROOVE_LIP, 2, g_len, centered=(True, False, False)).translate((0, rs.POST_AF / 2 - 1.0, 3)))
    # groove lips would stand 0.5 proud of the slimmed end: drop them inside the base socket (it holds the cable)
    p = p.cut(cq.Workplane("XY").box(rs.GROOVE_W + 0.2, 1.0, rs.BOSS_SOCK, centered=(True, False, False))
              .translate((0, rs.POST_AF / 2 - 0.7, 0)))
    return p


# --- stand-ins for checks ---
def pi_block():
    board = cq.Workplane("XY").box(PI_W, PI_L, PI_T, centered=(True, False, False)).translate((PI_X, Y_PI0, Z_PI))
    sd = cq.Workplane("XY").box(11, SD_OUT, 1.3, centered=(True, False, False)).translate((PI_X, Y_PI1, Z_PI + PI_T))
    hdr = cq.Workplane("XY").box(5.1, 51, HDR_TOP, centered=(True, False, False)).translate((PI_X + PI_W / 2 - 3.5, py(58.0), Z_PI + PI_T))
    csi = cq.Workplane("XY").box(17, 4.5, 1.5, centered=(True, False, False)).translate((PI_X, Y_PI0 - 0.5, Z_PI + PI_T))
    for x, y in pi_holes():
        board = board.cut(cq.Workplane("XY").center(x, y).circle(PI_HOLE_D / 2).extrude(5).translate((0, 0, Z_PI - 1)))
    for xp, w in PORTS.values():
        board = board.union(cq.Workplane("XY").box(PORT_OVER + 4, w, PORT_H, centered=(False, True, False))
                            .translate((PI_X - PI_W / 2 - PORT_OVER, py(xp), Z_PI + PI_T)))
    return board.union(sd).union(hdr).union(csi)


def cam_block():
    pcb = cq.Workplane("XY").box(CAMB_W, CAMB_T, CAMB_H, centered=(True, False, False)).translate((0, Y_CAMF, Z_CAM0))
    mod = cq.Workplane("XY").box(CAM_MOD, CAM_MOD_H, CAM_MOD, centered=(True, False, True)).translate((0, Y_CAMF - CAM_MOD_H, CAM_Z))
    return pcb.union(mod)


def on_bed(s, rot=None):
    return rs.on_bed(s, rot)


def build():
    h = head_body()
    parts = {
        "head": on_bed(h),
        "lid": on_bed(lid(), ((1, 0, 0), 180)),
        "slider": on_bed(slider(), ((1, 0, 0), -90)),
        "cup": on_bed(rs.cup()),
        "ball_stud": on_bed(rs.ball_stud()),
        "post": on_bed(post(), ((1, 0, 0), 90)),
        "base": on_bed(rs.base()),
    }
    return h, parts


if __name__ == "__main__":
    print(f"head {HW:.1f} x {HL:.1f} x {HB + LID_T:.1f}  lens z {CAM_Z:.1f} in head  post {POST_L:.1f}  "
          f"ribbon path {ribbon_path:.0f}/{RIBBON:.0f}")
    _, parts = build()
    for k, s in parts.items():
        export_part(s, fname(k))
