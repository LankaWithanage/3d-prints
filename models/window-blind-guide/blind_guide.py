"""Triangular guide that holds a window blind away from the frame. All sizes in mm.

Rebuilt in CadQuery from the outlines of my original Fusion 360 print (version 5).
The two sloped faces are at 45 degrees and the part prints flat on its long side.
"""
import sys
from math import sqrt
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from stl_export import export_part

LENGTH = 208.6      # long flat side
DEPTH = 38.1        # width of the guide
LEG = 5.14          # thickness of the sloped legs
FLOOR = 3.9         # thickness of the long side
TOE_R = 5.08        # rounded toe
TAB = 2.3           # thickness of the two side tabs
EDGE_R = 2.5        # rounding on the outside of the short leg

L_OUT = -LEG * sqrt(2)              # outer face of the left leg:  x - z = L_OUT
R_IN = LENGTH - LEG * sqrt(2)       # inner face of the right leg: x + z = R_IN


def sloped(d: float, s: float) -> tuple[float, float]:
    """Point where x - z = d and x + z = s."""
    return (s + d) / 2, (s - d) / 2


def build() -> cq.Workplane:
    cx, cz = L_OUT + TOE_R * sqrt(2) + TOE_R, TOE_R
    k = TOE_R / sqrt(2)
    outer = (cq.Workplane("XZ").moveTo(cx, 0).lineTo(LENGTH, 0).lineTo(*sloped(L_OUT, LENGTH)).lineTo(cx - k, cz + k)
             .threePointArc((cx - TOE_R * 0.92388, cz - TOE_R * 0.38268), (cx, 0)).close().extrude(-DEPTH))
    inner = (cq.Workplane("XZ").polyline([(15.8, FLOOR), (15.8, 8.8), sloped(0, 24.6), sloped(0, R_IN),
                                          (192.9, R_IN - 192.9), (192.9, FLOOR)]).close().extrude(-DEPTH))
    body = outer.cut(inner)
    corners = [sloped(58.0, 185.8), sloped(124.2, 185.8), sloped(124.2, R_IN + 1), sloped(58.0, R_IN + 1)]
    tab = cq.Workplane("XZ").polyline(corners).close().extrude(-TAB)
    body = body.union(tab).union(tab.translate((0, DEPTH - TAB, 0)))
    # round the outside edges of the left leg and its toe
    def outside(e: cq.Edge) -> bool:
        c = e.Center()
        on_side = abs(c.y) < 0.01 or abs(c.y - DEPTH) < 0.01
        return on_side and (abs(c.x - c.z - L_OUT) < 0.02 or (c.x < cx and c.z < cz + k and c.x - c.z < 3))
    edges = [e for e in body.edges().vals() if outside(e)]
    return cq.Workplane(obj=body.val().fillet(EDGE_R, edges))


if __name__ == "__main__":
    export_part(build(), Path(__file__).with_name("blind_guide"))
