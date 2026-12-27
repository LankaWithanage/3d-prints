"""Cable management box, 15 x 6.5 x 6.5 in (L x W x H, lid included).

Hides a power strip and its cable slack. Thin solid walls, no full floor: a
perimeter flange plus cross ribs the strip sits on. Cable openings:
- an arched slot at the bottom of each end wall, open to the bottom edge, so
  the box can be dropped over a strip that is already plugged in;
- a U-notch at the top of each end wall, closed over by the lid;
- the back wall (against the room wall, y = WIDTH) is a flat-top hex
  lattice: saves material and every cell is a cable pass-through.
- a U-notch at the top of the front wall, centred on each half.

The body is too long for the bed, so it is cut at mid-length into two halves
joined by bowtie keys: one at the top of each side wall (in a pilaster that
also stiffens the wall) and two in the seam rib on the bottom. The lid is two
panels that each drop onto their half; a finger notch where they meet.

Print: body_left + body_right (open side up, no supports), lid_half x2 (top
face down), bowtie_key_wall x2 + bowtie_key_rib x2 (+spares). Coordinates: x = length, y = width, z = up.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).parent.parent))  # shared helper lives in 3d/
from stl_export import export_part

IN = 25.4

LENGTH = 15 * IN            # 381 mm
WIDTH = 6.5 * IN            # 165.1 mm
HEIGHT = 6.5 * IN           # 165.1 mm, body + lid
SEAM_X = LENGTH / 2

WALL = 1.6                  # 4 lines at 0.4
OUTER_R = 6.0

LID_T = 2.0
BODY_H = HEIGHT - LID_T

# Base: no floor, just a flange around the bottom plus cross ribs
FLANGE_W = 10.0
FLANGE_T = 2.0
RIB_W = 8.0
RIB_H = 6.0
RIB_XS = (LENGTH * 0.25, LENGTH * 0.75)
SEAM_RIB_L = 20.0           # 10 each side of the seam
SEAM_RIB_H = 10.0

# Pilasters on the inside of the side walls at the seam carry the top keys
PIL_L = 20.0
PIL_D = 7.0                 # proud of the inner wall face

# Cable slots in the end walls, open at the bottom, round-topped
SLOT_W = 70.0
SLOT_H = 55.0

# Top notches in the end walls and front wall (the lid closes them into holes)
NOTCH_W = 40.0
NOTCH_D = 25.0
FRONT_NOTCH_XS = (SEAM_X / 2, SEAM_X * 1.5)   # one per half, on the front wall (y = 0)

# Back-wall hex lattice: flat-top hexes, so the sides print as 60 deg slopes
# (above horizontal) and the top is a 17 mm bridge; no supports
HEX_F = 30.0                # across flats (vertical)
HEX_STRUT = 4.0
HEX_MARGIN_END = 14.0       # solid frame at the corners
HEX_MARGIN_SEAM = 14.0      # each side of the seam (clears the pilaster)
HEX_Z0 = FLANGE_T + 12.0    # solid band at the bottom
HEX_Z1 = BODY_H - 14.0      # solid band under the lid

# Lid: plate resting on the wall tops, skirt hangs inside to locate it
LID_CLEAR = 0.5             # skirt to wall, per side (loose drop-in)
SKIRT_T = 1.6
SKIRT_H = 8.0
LID_SEAM_GAP = 0.3          # each lid panel stops this short of the seam
NOTCH_R = 12.0              # half of a finger hole at the seam, on each panel

# Bowtie keys (same joint as the cutlery tray / drawer organizer)
KEY_HALF_L = 10.0
KEY_END_W = 6.0
KEY_NECK_W = 3.4
KEY_GAP = 0.15              # per side
KEY_SHORT = 0.6
WALL_POCKET_D = 20.0
RIB_POCKET_D = 8.0
RIB_KEY_YS = (WIDTH * 0.3, WIDTH * 0.7)


def bowtie(half_l: float, end_w: float, neck_w: float, height: float) -> cq.Workplane:
    """Bowtie prism centred on the origin in XY (long axis along x), standing on z=0."""
    pts = [
        (-half_l, -end_w / 2), (0, -neck_w / 2), (half_l, -end_w / 2),
        (half_l, end_w / 2), (0, neck_w / 2), (-half_l, end_w / 2),
    ]
    return cq.Workplane("XY").polyline(pts).close().extrude(height)


def key(depth: float) -> cq.Workplane:
    g = KEY_GAP
    k = bowtie(KEY_HALF_L - g, KEY_END_W - 2 * g, KEY_NECK_W - 2 * g, depth - KEY_SHORT)
    return k.faces("<Z").edges().chamfer(0.4)


def box(lx, ly, lz, x, y, z):
    """Box with its min corner at (x, y, z)."""
    return cq.Workplane("XY").box(lx, ly, lz, centered=False).translate((x, y, z))


def rounded_rect(lx, ly, r, h, x, y, z):
    return box(lx, ly, h, x, y, z).edges("|Z").fillet(r)


def body(hexes: bool = True) -> cq.Workplane:
    shell = rounded_rect(LENGTH, WIDTH, OUTER_R, BODY_H, 0, 0, 0)
    inner = rounded_rect(LENGTH - 2 * WALL, WIDTH - 2 * WALL, OUTER_R - WALL, BODY_H + 2,
                         WALL, WALL, -1)
    b = shell.cut(inner)

    # bottom flange: a ring around the inside of the walls
    flange = rounded_rect(LENGTH, WIDTH, OUTER_R, FLANGE_T, 0, 0, 0).cut(
        rounded_rect(LENGTH - 2 * FLANGE_W, WIDTH - 2 * FLANGE_W, 3.0, FLANGE_T + 2,
                     FLANGE_W, FLANGE_W, -1))
    b = b.union(flange)

    for x in RIB_XS:
        b = b.union(box(RIB_W, WIDTH - 2 * WALL, RIB_H, x - RIB_W / 2, WALL, 0))
    b = b.union(box(SEAM_RIB_L, WIDTH - 2 * WALL, SEAM_RIB_H, SEAM_X - SEAM_RIB_L / 2, WALL, 0))

    # seam pilasters, full height from the bed so nothing overhangs
    for y0 in (WALL, WIDTH - WALL - PIL_D):
        b = b.union(box(PIL_L, PIL_D, BODY_H, SEAM_X - PIL_L / 2, y0, 0))

    # cable slots: arch open to the bottom, centred in each end wall
    r = SLOT_W / 2
    slot = (
        cq.Workplane("YZ").center(WIDTH / 2, -1)
        .rect(SLOT_W, SLOT_H - r + 1, centered=(True, False))   # straight sides up to the arch centre
        .extrude(FLANGE_W + 2)
        .union(cq.Workplane("YZ").center(WIDTH / 2, SLOT_H - r).circle(r).extrude(FLANGE_W + 2))
    )
    for x in (-1, LENGTH - FLANGE_W - 1):
        b = b.cut(slot.translate((x, 0, 0)))

    # top notches in the end walls, round-bottomed
    nr = NOTCH_W / 2
    notch = (
        box(FLANGE_W + 2, NOTCH_W, NOTCH_D - nr + 1, -1, WIDTH / 2 - nr, BODY_H - NOTCH_D + nr)
        .union(cq.Workplane("YZ").center(WIDTH / 2, BODY_H - NOTCH_D + nr).circle(nr)
               .extrude(FLANGE_W + 2).translate((-1, 0, 0)))
    )
    for x in (0, LENGTH - FLANGE_W):
        b = b.cut(notch.translate((x, 0, 0)))
    for x in FRONT_NOTCH_XS:
        front = (
            box(NOTCH_W, FLANGE_W + 2, NOTCH_D - nr + 1, x - nr, -1, BODY_H - NOTCH_D + nr)
            .union(cq.Workplane("XZ").center(x, BODY_H - NOTCH_D + nr).circle(nr)
                   .extrude(-(FLANGE_W + 2)).translate((0, -1, 0)))
        )
        b = b.cut(front)

    if hexes:
        b = b.cut(hex_lattice())

    return b.faces(">Z").edges().chamfer(0.4)


def hex_cell(cx: float, cz: float) -> cq.Workplane:
    """Flat-top hex prism through the back wall, centred at (cx, cz)."""
    rc = HEX_F / 3 ** 0.5    # circumradius = length of the flat top (the bridge)
    pts = [(cx + rc * math.cos(math.radians(60 * k)), cz + rc * math.sin(math.radians(60 * k)))
           for k in range(6)]
    return (cq.Workplane("XZ", origin=(0, WIDTH + 1, 0)).polyline(pts).close()
            .extrude(WALL + 2))     # XZ normal is -y, so this runs back into the wall


def hex_lattice() -> cq.Workplane:
    """Whole hexes only, each column centred in its zone; odd columns offset half a pitch."""
    rc = HEX_F / 3 ** 0.5
    pitch = HEX_F + HEX_STRUT           # vertical, centre to centre
    col = pitch * 3 ** 0.5 / 2          # horizontal, column to column
    zones = [(HEX_MARGIN_END, SEAM_X - HEX_MARGIN_SEAM), (SEAM_X + HEX_MARGIN_SEAM, LENGTH - HEX_MARGIN_END)]
    n_cols = int((zones[0][1] - zones[0][0] - 2 * rc) // col) + 1
    n_even = int((HEX_Z1 - HEX_Z0 - HEX_F) // pitch) + 1
    z_mid = (HEX_Z0 + HEX_Z1) / 2
    cells = None
    for x0, x1 in zones:
        x_start = (x0 + x1) / 2 - (n_cols - 1) * col / 2
        for c in range(n_cols):
            n = n_even if c % 2 == 0 else n_even - 1   # staggered columns interlock
            for r in range(n):
                cell = hex_cell(x_start + c * col, z_mid + (r - (n - 1) / 2) * pitch)
                cells = cell if cells is None else cells.union(cell)
    return cells


def half(i: int, whole: cq.Workplane) -> cq.Workplane:
    """Body half 0 (x < seam) or 1, with key pockets cut across the seam."""
    x0 = 0 if i == 0 else SEAM_X
    seg = whole.intersect(box(SEAM_X, WIDTH + 2, BODY_H + 2, x0, -1, -1))
    for y in ((WALL + PIL_D) / 2, WIDTH - (WALL + PIL_D) / 2):   # 1.3 mm skin outside
        seg = seg.cut(bowtie(KEY_HALF_L, KEY_END_W, KEY_NECK_W, WALL_POCKET_D + 1)
                      .translate((SEAM_X, y, BODY_H - WALL_POCKET_D)))
    for y in RIB_KEY_YS:
        seg = seg.cut(bowtie(KEY_HALF_L, KEY_END_W, KEY_NECK_W, RIB_POCKET_D + 1)
                      .translate((SEAM_X, y, SEAM_RIB_H - RIB_POCKET_D)))
    # halves differ (lattice is on one side only); move half 1 back to the origin
    return seg if i == 0 else seg.translate((-SEAM_X, 0, 0))


def lid_half() -> cq.Workplane:
    """End panel of the lid, modelled top face down (as printed); seam edge at x = 0."""
    span = SEAM_X - LID_SEAM_GAP
    plate = (
        cq.Workplane("XY").box(span, WIDTH, LID_T, centered=False)
        .edges("|Z and >X").fillet(OUTER_R)
    )
    # skirt: loop inside the walls; its seam side stays clear of the pilasters
    sx0 = PIL_L / 2 + 1.0 - LID_SEAM_GAP
    sx1 = span - WALL - LID_CLEAR
    sy0, sy1 = WALL + LID_CLEAR, WIDTH - WALL - LID_CLEAR
    outer = rounded_rect(sx1 - sx0, sy1 - sy0, OUTER_R - WALL - LID_CLEAR, SKIRT_H, sx0, sy0, LID_T)
    inner = rounded_rect(sx1 - sx0 - 2 * SKIRT_T, sy1 - sy0 - 2 * SKIRT_T, 2.0, SKIRT_H + 2,
                         sx0 + SKIRT_T, sy0 + SKIRT_T, LID_T - 1)
    skirt = outer.cut(inner).cut(box(SKIRT_T + 2, NOTCH_W + 2, SKIRT_H + 2,
                                      sx1 - SKIRT_T - 1, WIDTH / 2 - NOTCH_W / 2 - 1, LID_T))
    # and at the front-wall notch; both long sides are cut so one file serves
    # both panels (the second panel is the first turned 180 deg)
    fx = SEAM_X / 2 - LID_SEAM_GAP
    for y in (sy0 - 1, sy1 - SKIRT_T - 1):
        skirt = skirt.cut(box(NOTCH_W + 2, SKIRT_T + 2, SKIRT_H + 2, fx - NOTCH_W / 2 - 1, y, LID_T))
    lid = plate.union(skirt)   # skirt is open at the end-wall notch
    notch = cq.Workplane("XY").circle(NOTCH_R).extrude(LID_T + 2).translate((-LID_SEAM_GAP, WIDTH / 2, -1))
    lid = lid.cut(notch)
    return lid.faces("<Z").edges().fillet(0.8)   # soft top edge (faces the bed when printed)


if __name__ == "__main__":
    out = Path(__file__).parent
    print(f"box {LENGTH:.1f} x {WIDTH:.1f} x {HEIGHT:.1f} mm, body {BODY_H:.1f} mm + lid {LID_T} mm")
    whole = body()
    export_part(half(0, whole), out / "body_left")
    export_part(half(1, whole), out / "body_right")
    export_part(lid_half(), out / "lid_half")
    export_part(key(WALL_POCKET_D), out / "bowtie_key_wall")
    export_part(key(RIB_POCKET_D), out / "bowtie_key_rib")

    # slicer comparison only (print time with vs without the lattice); not part of the build
    if "--compare" in sys.argv:
        export_part(half(0, body(hexes=False)), out / "COMPARE_ONLY_body_left_no_hex")
