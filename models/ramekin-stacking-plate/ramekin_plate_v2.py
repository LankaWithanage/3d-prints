"""Ramekin plate v2: lean C2 with thinner groove walls .

v1 fit test: top pocket holds very well -> pocket unchanged (64.6 x 5 deep).
Changes vs v1:
  inner groove wall 5.2 -> 1.6 (2 lines of 0.8)  => centre hole 52 -> 59.2, base ledge 6.3 -> 2.7
  outer groove wall 1.6 -> 1.2                   => pitch 76.4 -> 76.0, ring OD 78 -> 77.2
Groove: 5 mm hold -> 5.5 deep with a 45 deg roof (no supports; v1 flat roof strung,
supports wouldn't come off). Outer wall vertical; roof runs from the outer wall top down 45 deg to the bed.
Plate 10 -> 12.5 tall.
"""
import cadquery as cq
from ramekin_plate import (GROOVE_OUT, GROOVE_IN, POCKET_R, POCKET_D, FLOOR, HERE,
                           export_part, on_bed_diagonal)

WALL_IN, WALL_OUT = 1.6, 1.2
GROOVE_D = 5.5                        # rim goes 5.0 in at its outer edge (r 36.9)
H = GROOVE_D + FLOOR + POCKET_D       # 12.5
HOLE_R = GROOVE_IN - WALL_IN          # 29.6
END_R = GROOVE_OUT + WALL_OUT         # 38.6
PITCH = 2 * GROOVE_OUT + WALL_OUT     # 76.0
CENTRES = [(-PITCH, 0), (0, 0), (PITCH, 0)]


def make_plate_v2():
    body = None
    for cx, cy in CENTRES:
        ring = cq.Workplane("XY").center(cx, cy).circle(END_R).extrude(H)
        body = ring if body is None else body.union(ring)
    body = body.union(cq.Workplane("XY").rect(2 * PITCH, 30).extrude(H))
    for cx, cy in CENTRES:
        groove = (cq.Workplane("XZ")
                  .polyline([(GROOVE_OUT - GROOVE_D, 0), (GROOVE_OUT, GROOVE_D), (GROOVE_OUT, 0)]).close()
                  .revolve(360, (0, 0, 0), (0, 1, 0)).translate((cx, cy, 0)))
        pocket = (cq.Workplane("XY").workplane(offset=H - POCKET_D).center(cx, cy)
                  .circle(POCKET_R).extrude(POCKET_D))
        hole = cq.Workplane("XY").center(cx, cy).circle(HOLE_R).extrude(H)
        body = body.cut(groove).cut(pocket).cut(hole)
    return body


if __name__ == "__main__":
    print(f"hole {2*HOLE_R:.1f}, ledge {POCKET_R-HOLE_R:.1f}, ring OD {2*END_R:.1f}, pitch {PITCH}")
    m = export_part(on_bed_diagonal(make_plate_v2()), HERE / "ramekin_plate")
    print(f"{m.volume / 1000 * 1.27:.0f} g if solid")
