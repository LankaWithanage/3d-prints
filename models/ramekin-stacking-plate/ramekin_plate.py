"""Ramekin stacking plate, layout C: row of 3, printed on the bed diagonal.

Replaces the rod cage (rods snapped coming off the bed, loose joints, wobbly).
15 ramekins = 5 layers of 3 cups with 4 plates between them.

Ramekin: rim OD 73.8, base OD 64, height 37.1.
One plate, in use (groove side down, which is also how it prints):
  underside groove - the 3 lower rims drop in (0.5 radial clearance outside)
  top pocket       - the next cup's base sits on a ledge, straight 5 mm wall, no lead-in
                     (glass stacker lesson: a top chamfer lets the dish ride out)
  centre hole      - open under each cup to save plastic and time
Outline: rectangle with fully rounded ends, so the 231 mm row fits the 225 bed diagonal.
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from stl_export import export_part  # noqa: E402

RIM_R, BASE_R = 73.8 / 2, 64.0 / 2
RIM_WALL_MAX = 5.0                  # rim wall not measured; groove takes rims up to this thick
WALL = 1.6

GROOVE_OUT = RIM_R + 0.5            # 37.4
GROOVE_IN = RIM_R - RIM_WALL_MAX - 0.7   # 31.2
GROOVE_D = 3.0
FLOOR = 2.0
POCKET_R = BASE_R + 0.3             # 32.3 -> 64.6 pocket
POCKET_D = 5.0
HOLE_R = 26.0                       # open centre; ledge 26 -> 32.3 carries the cup
H = GROOVE_D + FLOOR + POCKET_D     # 10

PITCH = 2 * GROOVE_OUT + WALL       # 76.4: neighbouring grooves share one wall
END_R = GROOVE_OUT + WALL           # 39
LENGTH = 2 * PITCH + 2 * END_R      # 230.8
WIDTH = 2 * END_R                   # 78
CENTRES = [(-PITCH, 0), (0, 0), (PITCH, 0)]


def make_plate():
    body = (cq.Workplane("XY").slot2D(LENGTH, WIDTH).extrude(H)
            .faces("<Z").edges().chamfer(0.3))           # elephant foot
    for cx, cy in CENTRES:
        groove = (cq.Workplane("XY").center(cx, cy)
                  .circle(GROOVE_OUT).circle(GROOVE_IN).extrude(GROOVE_D))
        pocket = (cq.Workplane("XY").workplane(offset=H - POCKET_D).center(cx, cy)
                  .circle(POCKET_R).extrude(POCKET_D))
        hole = cq.Workplane("XY").center(cx, cy).circle(HOLE_R).extrude(H)
        body = body.cut(groove).cut(pocket).cut(hole)
    return body


def make_plate_lean():
    """Same joints, outline = 3 overlapping rings (no fill between and beside the cups)."""
    body = None
    for cx, cy in CENTRES:
        ring = cq.Workplane("XY").center(cx, cy).circle(END_R).extrude(H)
        body = ring if body is None else body.union(ring)
    # 30 mm spine along the row so the necks between rings aren't just 16 mm wide
    body = body.union(cq.Workplane("XY").rect(2 * PITCH, 30).extrude(H))
    # (no edge chamfer here: OCC can't chamfer the ring cusps; the profile's -0.2 first-layer offset covers elephant foot)
    for cx, cy in CENTRES:
        groove = (cq.Workplane("XY").center(cx, cy)
                  .circle(GROOVE_OUT).circle(GROOVE_IN).extrude(GROOVE_D))
        pocket = (cq.Workplane("XY").workplane(offset=H - POCKET_D).center(cx, cy)
                  .circle(POCKET_R).extrude(POCKET_D))
        hole = cq.Workplane("XY").center(cx, cy).circle(HOLE_R).extrude(H)
        body = body.cut(groove).cut(pocket).cut(hole)
    return body


def on_bed_diagonal(part):
    return part.rotate((0, 0, 0), (0, 0, 1), 45)


if __name__ == "__main__":
    print(f"plate {LENGTH:.1f} x {WIDTH:.1f} x {H}, pitch {PITCH}, pocket {2 * POCKET_R}, "
          f"groove {2 * GROOVE_IN:.1f}-{2 * GROOVE_OUT:.1f}")
    p = make_plate()
    m = export_part(on_bed_diagonal(p), HERE / "08_plate_row3")
    print(f"diagonal footprint {m.extents[0]:.1f} x {m.extents[1]:.1f}; {m.volume / 1000 * 1.27:.0f} g if solid")
    m2 = export_part(on_bed_diagonal(make_plate_lean()), HERE / "10_plate_row3_lean")
    print(f"lean: {m2.volume / 1000 * 1.27:.0f} g if solid")
