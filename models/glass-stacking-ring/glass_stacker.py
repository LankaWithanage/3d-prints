"""Stacking ring for the cut-crystal rocks glass.

Measured: rim OD (A) 81, base OD (C) 79, height (E) 100.4.
Assumed (not measured): rim wall (B) <= 3.5 mm, flat base underside (D).

One ring sits between two glasses:
  underside groove  - the lower glass's rim drops in (0.5 radial slip clearance)
  top pocket        - the upper glass's base sits on a ledge (0.5 radial clearance)
Centre is open; ~8 mm tall. Prints as used (groove down): the groove roof is a
4.2 mm bridge, nothing else overhangs, so no supports.
"""
import sys
from pathlib import Path

import cadquery as cq

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from stl_export import export_part  # noqa: E402

RIM_OD, BASE_OD = 81.0, 79.0
CLR = 0.5                      # radial slip clearance (printer tuning: 0.40-0.50)
WALL = 1.6                     # 4 lines at 0.4
RIM_WALL_MAX = 3.5             # groove fits rims up to this thick

GROOVE_OUT = RIM_OD / 2 + CLR                  # 41.0
GROOVE_IN = RIM_OD / 2 - RIM_WALL_MAX - 0.7    # 36.8
GROOVE_DEPTH = 3.0
FLOOR = 2.0
POCKET_R = BASE_OD / 2 + 0.2                   # 39.7 = 79.4 pocket (v1 40.0 had play, v2 79.6 snug)
POCKET_DEPTH = 5.0                             # v2: straight wall, no lead-in (v1 3.0 with 45 deg top let the glass ride out)
R_OUT = GROOVE_OUT + WALL                      # 42.6
R_IN = GROOVE_IN - WALL                        # 35.2
Z_LEDGE = GROOVE_DEPTH + FLOOR                 # 5.0
H = Z_LEDGE + POCKET_DEPTH                     # 8.0


def ring() -> cq.Workplane:
    pts = [
        # small chamfers (0.3) so each bed foot stays >= 1.0 mm = 2 first-layer lines
        (R_IN, 0), (GROOVE_IN - 0.3, 0), (GROOVE_IN, 0.3),         # lead-in, inner
        (GROOVE_IN, GROOVE_DEPTH), (GROOVE_OUT, GROOVE_DEPTH),       # groove roof (bridge)
        (GROOVE_OUT, 0.3), (GROOVE_OUT + 0.3, 0),                    # lead-in, outer
        (R_OUT - 0.3, 0), (R_OUT, 0.3),                              # elephant-foot chamfer
        (R_OUT, H), (POCKET_R, H),                                   # straight pocket wall, no lead-in
        (POCKET_R, Z_LEDGE), (R_IN, Z_LEDGE),                        # seat ledge
    ]
    # profile in the XZ plane (x = radius), revolved about the Z axis
    return (cq.Workplane("XZ").polyline(pts).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)))


if __name__ == "__main__":
    print(f"groove r {GROOVE_IN}-{GROOVE_OUT}, pocket r {POCKET_R}, "
          f"OD {2 * R_OUT}, ID {2 * R_IN}, H {H}")
    m = export_part(ring(), HERE / "01_glass_stacker_ring")
    print(f"~{m.volume / 1000 * 1.27:.1f} g PETG")
