"""ESP32-CAM desk stand.

Desk stand that holds the ESP32-CAM + OV5640 about 22 cm above the desk,
aimed by a ball joint. The whole board stack (ESP32-CAM on its MB base) lives in the head,
because the camera ribbon is only 53 mm; only the USB cable runs down the post.

Measured (mm): camera body D 8.7 square, depth E 6, ribbon F 53, stack height G 17.2,
ESP32-CAM H 40.1 x I 27.4, USB overhang K 3 on the SAME end as the camera socket,
socket centre L 14.7 from that end. Assumed: MB base same outline as the ESP32-CAM (J not given),
micro-USB centred on the MB end, low on the stack.
Desk: lens 45 cm from the screen, screen middle 35 cm up -> lens at 22 cm tilts 16 deg up.

Parts (print order, numbered):
  01 coupon cups     ball sockets at 3 clearances (pick the one that holds best)
  02 ball stud       ball + octagon spigot into the post top (also the final part)
  03 coupon post end stud socket fit, 2 clearances
  04 coupon front    head front: lens window, camera pocket, slider track, lid bosses
  05 slider          sliding lens cover (also the final part)
  06 cup             ball socket with clamp screw, screws under the head
  07 head            body holding the board stack
  08 lid             head lid, 2 x M2 screws + back tab
  09 post            176 mm octagon post, printed lying flat, cable groove
  10 base            110 mm round base with post socket and cable groove

Hardware: M2 heat-set inserts x2 + M2x6 screws x2 (lid); M2.5 inserts x3 + M2.5x6 x2 (cup to
head) + M2.5x10 x1 (ball clamp).
"""
import math
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from stl_export import export_part  # noqa: E402

NUM = {"coupon_cups": 1, "ball_stud": 2, "coupon_post_end": 3, "coupon_front": 4, "slider": 5,
       "cup": 6, "head": 7, "lid": 8, "post": 9, "base": 10}


def fname(key: str) -> Path:
    return HERE / f"{NUM[key]:02d}_{key}"


# ---------------- measured / chosen ----------------
CAM_W, CAM_D, RIBBON = 10.0, 6.0, 53.0         # v3: measured 10 wide (not 8.7), ribbon 9.5 wide
STACK_H = 18.0
BOARD_L, BOARD_W = 42.0, 28.0                  # MB base 42 long, stack 28 wide (v3 measured)
USB_OVER, SOCKET_FROM_END = 3.0, 14.7
LENS_Z = 220.0                      # lens centre above the desk
CLR = 0.4                           # board / pocket side clearance

# ---------------- head (head coords: front face y=0, back y=+L, bottom z=0, x centred) -------
WALL, FRONT, FLOOR = 2.0, 3.5, 3.5
SIDE = 2.5                                     # side rails only: sides are open (v3)
IN_W = BOARD_W + 2 * CLR            # 28.0
FRONT_ZONE = 8.5                    # camera pocket between front wall and board
IN_L = FRONT_ZONE + BOARD_L + USB_OVER + 0.4      # 51.5
IN_H = 22.5                         # stack 17.2 + ~3.8 for the ribbon over the top
HW = IN_W + 2 * SIDE
HL = FRONT + IN_L + WALL            # 57
HB = FLOOR + IN_H                   # body height 24.5
LID_T = 2.0
Y_IN0, Y_IN1 = FRONT, FRONT + IN_L
BOARD_Y0 = Y_IN0 + FRONT_ZONE - 0.0            # board front edge 11.5
BOARD_Y1 = BOARD_Y0 + BOARD_L                  # 51.6
SOCKET_Y = BOARD_Y1 - SOCKET_FROM_END          # 36.9
CAM_Z = FLOOR + 11.0                           # lens centre height in the head
POCKET = CAM_W + 0.7                           # 10.7: 0.35 a side (v2 had 0.1 and the camera would not go in)
RIB = 1.2
POCKET_Y1 = Y_IN0 + CAM_D + 0.5                # back of camera
LENS_HOLE = 8.5

# ribbon budget: camera top edge -> over the board -> into the socket
cam_top = CAM_Z + CAM_W / 2
ribbon_path = ((FLOOR + STACK_H + 1.8) - cam_top) + (SOCKET_Y - (Y_IN0 + CAM_D / 2)) + 2 * (math.pi / 2 * 1.5) + 3.0
assert ribbon_path < RIBBON - 6, f"ribbon too short: needs {ribbon_path:.1f} of {RIBBON}"
assert POCKET_Y1 + RIB < BOARD_Y0, "camera pocket hits the board"

# slider track (dovetail, 45 deg) on the front face
TRACK_Z0, TRACK_Z1 = CAM_Z - 7, CAM_Z + 7      # opening on the face (14 tall)
TRACK_D = 1.8
TRACK_X0, TRACK_X1 = -5.6, HW / 2 + 1          # stop at the left, open at the right end
SL_CLR, SL_T, SL_LEN = 0.25, 1.6, 11.0

# ---------------- ball joint ----------------
BALL_R = 8.0
NECK_D = 9.0                                   # stud prints upright; 9 mm neck, load is ~40 g
SPIG_AF = 10.0
CUP_D, CUP_H = 32.0, 19.0                      # tall enough to hold the ball top and the cone roof
CUP_BALL_Z = 6.5                               # ball centre above the cup opening face
CUP_OPEN_R = 7.65                              # snap lip: 0.35 under the ball radius (v2 had 7.2 = 0.8, would not snap)
CUP_FLEX_H = 8.5                               # 4 flex slots up from the opening, past the ball equator (6.5)
CUP_LEADIN = 1.8                               # lead-in chamfer at the opening
CUP_FIT = 0.2                                  # cavity radius = ball + this (coupon: 0.1/0.2/0.3)
CUP_INS_R = 10.75
CLAMP_Y, CLAMP_Z = BALL_R + 0.2 + 3.6, 4.2      # clamp screw axis (along x, across the slot)
CLAMP_INS_X0 = -1.2                            # insert inner end (slot is at x 0 +-0.8)
CLAMP_HEAD_X = 2.5                             # screw head seat; M2.5x10 then reaches x -7.5
CLAMP_SCREW = 10.0                              # M2.5 inserts, cup -> head floor
CUP_Y = (BOARD_Y0 + BOARD_Y1) / 2              # under the board middle
M25_INS = (3.6, 6.0)
M2_INS = (3.2, 4.5)

assert CUP_BALL_Z + BALL_R + CUP_FIT + 0.8 < CUP_H, "ball top hits the head floor"
assert CLAMP_HEAD_X - CLAMP_SCREW < CLAMP_INS_X0 - 4.0, "clamp screw too short for its insert"

# ---------------- post + base ----------------
POST_AF = 16.0
SOCK_CLR = 0.4                                 # v3: 0.15 was far too tight
BASE_SOCK_CLR = 0.15                           # base already printed v2; the post bottom is slimmed instead
GROOVE_W, GROOVE_D, GROOVE_LIP = 4.0, 3.6, 3.3  # USB cable groove (lip opening 3.3)
BASE_R, BASE_T = 55.0, 7.0
BOSS_D, BOSS_H, BOSS_SOCK = 28.0, 26.0, 22.0

STUD_SPIG = 12.0
STUD_NECK_TOP = 1.25 + 4.0                      # shoulder + neck below the ball
STUD_BALL_C = STUD_NECK_TOP + math.sqrt(BALL_R**2 - (NECK_D / 2) ** 2)   # ball centre above post top
HEAD_BOTTOM = LENS_Z - CAM_Z
BALL_Z = HEAD_BOTTOM - (CUP_H - CUP_BALL_Z)
POST_BOT = BASE_T + BOSS_H - BOSS_SOCK
POST_TOP = BALL_Z - STUD_BALL_C
POST_L = POST_TOP - POST_BOT


def octagon(af: float, h: float, wp: cq.Workplane | None = None) -> cq.Workplane:
    wp = wp or cq.Workplane("XY")
    return wp.polygon(8, af / math.cos(math.pi / 8)).extrude(h).rotate((0, 0, 0), (0, 0, 1), 22.5)


# =============================== ball stud ===============================
def ball_stud() -> cq.Workplane:
    """Assembly coords: post top at z=0. Prints as modelled (spigot on the bed, brim)."""
    spig = octagon(SPIG_AF, STUD_SPIG).faces("<Z").edges().chamfer(0.8).translate((0, 0, -STUD_SPIG))
    shoulder = cq.Workplane("XY").add(cq.Solid.makeCone(SPIG_AF / 2, NECK_D / 2, 1.25)).translate((0, 0, 0))
    neck = cq.Workplane("XY").circle(NECK_D / 2).extrude(STUD_BALL_C).translate((0, 0, 1.25))
    # 45 deg cone under the ball so its lower side prints without a steep overhang
    zc = STUD_BALL_C
    r45 = BALL_R * math.sin(math.radians(45))
    z45 = zc - BALL_R * math.cos(math.radians(45))
    cone = cq.Workplane("XY").add(cq.Solid.makeCone(NECK_D / 2, r45, r45 - NECK_D / 2,
                                                    cq.Vector(0, 0, z45 - (r45 - NECK_D / 2))))
    ball = cq.Workplane("XY").sphere(BALL_R).translate((0, 0, zc))
    return spig.union(shoulder).union(neck).union(cone).union(ball)


# =============================== cup ===============================
def cup(fit: float = CUP_FIT, d: float = CUP_D, inserts: bool = True, clamp: bool = True) -> cq.Workplane:
    """Cup coords: opening face z=0 (on the bed), top face z=CUP_H screws under the head."""
    body = cq.Workplane("XY").circle(d / 2).extrude(CUP_H).faces("<Z").edges().chamfer(1.0)
    rc = BALL_R + fit
    cav = cq.Workplane("XY").sphere(rc).translate((0, 0, CUP_BALL_Z))
    # 45 deg cone roof instead of the upper dome (prints without a flat roof)
    zt = CUP_BALL_Z + rc * math.sin(math.radians(45))
    rt = rc * math.cos(math.radians(45))
    roof = cq.Workplane("XY").add(cq.Solid.makeCone(rt, 0.01, rt, cq.Vector(0, 0, zt)))
    lip_top = CUP_BALL_Z - math.sqrt(rc**2 - CUP_OPEN_R**2)
    opening = cq.Workplane("XY").circle(CUP_OPEN_R).extrude(lip_top + 0.01)
    flare = cq.Workplane("XY").add(cq.Solid.makeCone(CUP_OPEN_R + CUP_LEADIN, CUP_OPEN_R, CUP_LEADIN))
    body = body.cut(cav).cut(roof).cut(opening).cut(flare)
    # flex slots so the lip can spring over the ball (the +y one is the clamp slot below)
    for ang in (0, 180, 270):                   # +x, -x, -y
        body = body.cut(cq.Workplane("XY").box(d / 2 + 1, 1.2, CUP_FLEX_H, centered=(False, True, False))
                        .rotate((0, 0, 0), (0, 0, 1), ang))
    if clamp:
        # slot on +y side, clamp screw across it (insert pressed in from the -x side)
        slot = cq.Workplane("XY").box(1.6, d, 10.0, centered=(True, False, False))
        body = body.cut(slot)
        ys, zs = CLAMP_Y, CLAMP_Z
        x_out = math.sqrt((d / 2) ** 2 - ys**2)
        clear = cq.Workplane("YZ").workplane(offset=-x_out - 1).center(ys, zs).circle(1.45).extrude(2 * x_out + 2)
        # insert sits right beside the slot (x -1.2..-7.2), pressed in from the -x face down a 3.6 bore
        ins = cq.Workplane("YZ").workplane(offset=-x_out - 1).center(ys, zs).circle(M25_INS[0] / 2).extrude(x_out + 1 - CLAMP_INS_X0)
        head = cq.Workplane("YZ").workplane(offset=CLAMP_HEAD_X).center(ys, zs).circle(2.6).extrude(x_out)
        body = body.cut(clear).cut(ins).cut(head)
    if inserts:
        for sx in (-1, 1):
            body = body.cut(cq.Workplane("XY").workplane(offset=CUP_H - M25_INS[1])
                            .center(sx * CUP_INS_R, 0).circle(M25_INS[0] / 2).extrude(M25_INS[1] + 1))
    return body


# =============================== head ===============================
HEX_D, HEX_WEB = 7.0, 1.6                      # hex point-to-point (vertical), web between holes
HEX_ZONE = (Y_IN0 + 8.0, Y_IN1 - 0.5, FLOOR + 2.0, HB - 2.0)   # y0, y1, z0, z1 kept inside a solid rim


def hex_sides() -> cq.Workplane:
    """Flat-top hexagons (3.5 mm bridge on top, 60 deg sides) in columns along the side walls."""
    y0, y1, z0, z1 = HEX_ZONE
    r = HEX_D / 2                                   # HEX_D = point to point, horizontal
    flats = HEX_D * math.cos(math.radians(30))      # hole height
    pz = flats + HEX_WEB
    py = 1.5 * r + HEX_WEB * math.cos(math.radians(30))
    pts = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 60)]
    ncol = int((y1 - y0 - HEX_D) // py) + 1
    yc = (y0 + y1) / 2 - (ncol - 1) * py / 2        # centre the pattern along the wall
    cut = None
    for c in range(ncol):
        zc = z0 + flats / 2 + (pz / 2 if c % 2 else 0)
        while zc + flats / 2 <= z1 + 1e-6:
            h = (cq.Workplane("YZ").workplane(offset=-HW / 2 - 1)
                 .polyline([(yc + dy, zc + dz) for dy, dz in pts]).close().extrude(HW + 2))
            cut = h if cut is None else cut.union(h)
            zc += pz
        yc += py
    return cut.cut(cq.Workplane("XY").box(IN_W - 0.02, HL, HB * 2, centered=(True, False, True)))


def head_body() -> cq.Workplane:
    b = (cq.Workplane("XY").box(HW, HL, HB, centered=(True, False, False))
         .edges("|Z").fillet(3.0).faces("<Z").edges().chamfer(0.6))
    b = b.cut(cq.Workplane("XY").box(IN_W, IN_L, IN_H + 1, centered=(True, False, False))
              .translate((0, Y_IN0, FLOOR)))
    # camera pocket: U-channel open at the top, block below it down to the floor
    pocket_out = (cq.Workplane("XY").box(POCKET + 2 * RIB, POCKET_Y1 + RIB - Y_IN0, CAM_Z + POCKET / 2 + 1 - FLOOR,
                                         centered=(True, False, False)).translate((0, Y_IN0, FLOOR)))
    pocket_in = (cq.Workplane("XY").box(POCKET, POCKET_Y1 - Y_IN0, 30, centered=(True, False, False))
                 .translate((0, Y_IN0 - 0.01, CAM_Z - POCKET / 2)))
    b = b.union(pocket_out.cut(pocket_in))
    # lid screw bosses in the front corners
    for sx in (-1, 1):
        bx = sx * (POCKET / 2 + RIB + 0.95 + 3.2)
        boss = cq.Workplane("XY").center(bx, Y_IN0 + 3.4).circle(3.2).extrude(HB - FLOOR).translate((0, 0, FLOOR))
        b = b.union(boss).cut(cq.Workplane("XY").center(bx, Y_IN0 + 3.4).circle(M2_INS[0] / 2)
                              .extrude(M2_INS[1] + 0.5).translate((0, 0, HB - M2_INS[1])))
    # lens window + outward 40 deg chamfer
    win = cq.Workplane("XZ").center(0, CAM_Z).circle(LENS_HOLE / 2).extrude(-(FRONT + 0.5)).translate((0, -0.2, 0))
    flare_len = FRONT - TRACK_D
    cone = cq.Workplane("XY").add(cq.Solid.makeCone(LENS_HOLE / 2 + flare_len * math.tan(math.radians(40)),
                                                    LENS_HOLE / 2, flare_len,
                                                    cq.Vector(0, TRACK_D, CAM_Z), cq.Vector(0, 1, 0)))
    b = b.cut(win).cut(cone)
    # dovetail slider track
    prof = [(-0.6, TRACK_Z0), (0.0, TRACK_Z0), (TRACK_D, TRACK_Z0 - TRACK_D), (TRACK_D, TRACK_Z1 + TRACK_D),
            (0.0, TRACK_Z1), (-0.6, TRACK_Z1)]
    track = cq.Workplane("YZ").workplane(offset=TRACK_X0).polyline(prof).close().extrude(TRACK_X1 - TRACK_X0)
    b = b.cut(track)
    # micro-USB plug opening in the back wall (plug overmold goes into the wall)

    # groove for the lid's back tab
    b = b.cut(cq.Workplane("XY").box(14.4, 1.2, 1.5, centered=(True, False, False))
              .translate((0, Y_IN1, HB - 2.7)))
    # honeycomb sides (v3b): point-up hexagons print in the upright walls without supports
    b = b.cut(hex_sides())
    # USB plug notch: the port sits only 0.8-3.7 above the floor, so the plug body needs the floor cut away
    b = b.cut(cq.Workplane("XY").box(12.0, HL - (Y_IN1 - 3.0) + 1, FLOOR + 7.0, centered=(True, False, False))
              .translate((0, Y_IN1 - 3.0, -0.5)))
    # cup screws: counterbored from inside, heads sit flush under the MB base
    for sx in (-1, 1):
        b = b.cut(cq.Workplane("XY").center(sx * CUP_INS_R, CUP_Y).circle(1.45).extrude(FLOOR + 1).translate((0, 0, -0.5)))
        b = b.cut(cq.Workplane("XY").center(sx * CUP_INS_R, CUP_Y).circle(2.6).extrude(3).translate((0, 0, 1.3)))
    return b


def lid() -> cq.Workplane:
    """Head coords (z from HB up). Prints upside down (top on the bed)."""
    l = (cq.Workplane("XY").box(HW, HL, LID_T, centered=(True, False, False))
         .edges("|Z").fillet(3.0).faces(">Z").edges().fillet(0.8).translate((0, 0, HB)))
    for sx in (-1, 1):
        bx = sx * (POCKET / 2 + RIB + 0.95 + 3.2)
        l = l.cut(cq.Workplane("XY").center(bx, Y_IN0 + 3.4).circle(1.2).extrude(5).translate((0, 0, HB - 1)))
        l = l.cut(cq.Workplane("XY").center(bx, Y_IN0 + 3.4).circle(2.1).extrude(2).translate((0, 0, HB + LID_T - 1.1)))
    # back tab: stem down inside the back wall, then into the wall groove
    stem = cq.Workplane("XY").box(14, 1.0, 2.6, centered=(True, False, False)).translate((0, Y_IN1 - 1.0, HB - 2.6))
    tab = cq.Workplane("XY").box(14, 1.0, 1.1, centered=(True, False, False)).translate((0, Y_IN1 - 0.01, HB - 2.5))
    l = l.union(stem).union(tab)
    # hold-down ribs on the board's long edges (clear of the SD slot and the ribbon)
    for sx in (-1, 1):
        rib = (cq.Workplane("XY").box(1.2, 26, HB - (FLOOR + STACK_H) - 0.3, centered=(True, False, False))
               .translate((sx * (BOARD_W / 2 - 1.2), BOARD_Y0 + 8, FLOOR + STACK_H + 0.3)))
        l = l.union(rib)
    # vents
    for i in range(5):
        l = l.cut(cq.Workplane("XY").box(1.6, 18, 4, centered=(True, False, False))
                  .translate((-8 + 4 * i, BOARD_Y0 + 12, HB - 1)))
    return l


def slider() -> cq.Workplane:
    """Head coords, closed position (covers the lens). Prints back face down."""
    yb, yf = TRACK_D - 0.05, TRACK_D - 0.05 - SL_T
    zb0, zb1 = TRACK_Z0 - TRACK_D + SL_CLR, TRACK_Z1 + TRACK_D - SL_CLR
    d = SL_T  # 45 deg sides
    prof = [(yb, zb0), (yb, zb1), (yf, zb1 - d), (yf, zb0 + d)]
    s = cq.Workplane("YZ").workplane(offset=-SL_LEN / 2).polyline(prof).close().extrude(SL_LEN)
    for i in (-1, 0, 1):   # grip ridges
        s = s.union(cq.Workplane("XY").box(1.0, 0.7, 8, centered=(True, False, True))
                    .translate((i * 3.0, yf - 0.7, CAM_Z)))
    return s


# =============================== post + base ===============================
def post() -> cq.Workplane:
    """Assembly coords, bottom at z=0 (sits in the base socket). Prints lying flat, groove up."""
    p = octagon(POST_AF, POST_L)
    sock = octagon(SPIG_AF + 2 * SOCK_CLR, STUD_SPIG + 0.5).translate((0, 0, POST_L - STUD_SPIG - 0.5 + 0.01))
    p = p.cut(sock)
    # bottom end slimmed to fit the base socket; shifted -y so the bed face (+y) stays flat on the bed
    slim = octagon(POST_AF - 0.5, BOSS_SOCK).translate((0, -0.25, 0))
    p = p.cut(octagon(POST_AF + 4, BOSS_SOCK).cut(slim))
    # cable groove on the +y (back) face, stopping short of the stud socket
    g_len = POST_L - 16 - 3
    groove = cq.Workplane("XY").box(GROOVE_W, GROOVE_D + 1, g_len, centered=(True, False, False)) \
        .translate((0, POST_AF / 2 - GROOVE_D, 3))
    lips = cq.Workplane("XY").box(GROOVE_W, 0.6, g_len, centered=(True, False, False)) \
        .translate((0, POST_AF / 2 - 0.6, 3))
    p = p.cut(groove).union(lips).cut(
        cq.Workplane("XY").box(GROOVE_LIP, 2, g_len, centered=(True, False, False)).translate((0, POST_AF / 2 - 1.0, 3)))
    # the groove lips would stand proud of the slimmed end: drop them inside the base socket
    return p.cut(cq.Workplane("XY").box(GROOVE_W + 0.2, 1.0, BOSS_SOCK, centered=(True, False, False))
                 .translate((0, POST_AF / 2 - 0.7, 0)))


def base() -> cq.Workplane:
    b = cq.Workplane("XY").circle(BASE_R).extrude(BASE_T).faces(">Z").edges().chamfer(2.0) \
        .faces("<Z").edges().chamfer(0.6)
    boss = cq.Workplane("XY").circle(BOSS_D / 2).extrude(BOSS_H).translate((0, 0, BASE_T))
    b = b.union(boss)
    try:
        b = b.edges(cq.selectors.NearestToPointSelector((BOSS_D / 2, 0, BASE_T))).fillet(4.0)
    except Exception:
        pass
    b = b.cut(octagon(POST_AF + 2 * BASE_SOCK_CLR, BOSS_SOCK + 1).translate((0, 0, BASE_T + BOSS_H - BOSS_SOCK)))
    # cable: down the back of the boss, then out along the top of the disc
    b = b.cut(cq.Workplane("XY").box(GROOVE_W + 0.4, 4.2, BOSS_H + 1, centered=(True, False, False))
              .translate((0, BOSS_D / 2 - 3.8, BASE_T - 0.01)))
    b = b.cut(cq.Workplane("XY").box(GROOVE_W + 0.4, BASE_R, 3.6, centered=(True, False, False))
              .translate((0, BOSS_D / 2 - 3.8, BASE_T - 3.5)))
    return b


# =============================== coupons ===============================
def coupon_cups() -> cq.Workplane:
    out = None
    for i, fit in enumerate((0.1, 0.2, 0.3)):
        c = cup(fit, d=28.0, inserts=False)
        for k in range(i + 1):   # 1/2/3 notches = fit 0.1/0.2/0.3
            c = c.cut(cq.Workplane("XY").box(1.2, 3, 2, centered=(True, False, False))
                      .translate((-6 + 3 * k, -15.5, CUP_H - 1.5)))
        c = c.translate((i * 32 - 32, 0, 0))
        out = c if out is None else out.union(c)
    return out


def coupon_post_end() -> cq.Workplane:
    """30 mm of post with the stud socket at 0.15 (one end) and 0.25 (other end)."""
    L = 30.0
    p = octagon(POST_AF, L)
    p = p.cut(octagon(SPIG_AF + 0.30, STUD_SPIG + 0.5).translate((0, 0, L - STUD_SPIG - 0.5 + 0.01)))
    p = p.cut(octagon(SPIG_AF + 0.50, STUD_SPIG + 0.5).translate((0, 0, -0.01)))
    p = p.cut(cq.Workplane("XY").box(1.2, 2, 3).translate((0, POST_AF / 2, 2)))   # notch marks the 0.25 end
    return p


def coupon_front(h: cq.Workplane) -> cq.Workplane:
    return h.intersect(cq.Workplane("XY").box(HW + 2, 13.0, HB + 2, centered=(True, False, False)).translate((0, -1, -1)))


# =============================== export ===============================
def on_bed(s: cq.Workplane, rot=None) -> cq.Workplane:
    if rot:
        s = s.rotate((0, 0, 0), rot[0], rot[1])
    bb = s.val().BoundingBox()
    return s.translate((-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))


def build():
    h = head_body()
    parts = {
        "coupon_cups": on_bed(coupon_cups()),
        "ball_stud": on_bed(ball_stud()),
        "coupon_post_end": on_bed(coupon_post_end(), ((1, 0, 0), 90)),
        "coupon_front": on_bed(coupon_front(h)),
        "slider": on_bed(slider(), ((1, 0, 0), -90)),
        "cup": on_bed(cup()),
        "head": on_bed(h),
        "lid": on_bed(lid(), ((1, 0, 0), 180)),
        "post": on_bed(post(), ((1, 0, 0), 90)),
        "base": on_bed(base()),
    }
    return h, parts


if __name__ == "__main__":
    print(f"post length {POST_L:.1f}  ball centre z {BALL_Z:.1f}  head bottom {HEAD_BOTTOM:.1f}  "
          f"head {HW}x{HL}x{HB + LID_T}  ribbon path {ribbon_path:.1f}/{RIBBON}")
    _, parts = build()
    for k, s in parts.items():
        export_part(s, fname(k))
