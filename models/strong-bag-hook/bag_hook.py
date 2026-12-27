"""Bag wall hook v2: replaces an earlier hook that tore off at the back plate.

Why v1 failed :
- The back plate was only 2 mm thick. The screw sits ~25 mm above the arm,
  so the bag's weight levers the arm down around the bottom of the brace and
  bends the 2 mm strip between the screw and the arm. That strip worked out
  to roughly 50-60 MPa with a 4.2 kg bag, above what printed layers hold.
- The torn strands show the layers peeled apart, so the arm-to-plate joint
  was probably held only by layer adhesion (plate printed flat on the bed).

v2 (same anchor and screw, same peg spacing for the bag strap):
- Back plate 6 mm thick and 30 mm wide: about 10x stiffer and stronger where
  v1 tore (~6 MPa at 4.2 kg, roughly 7x margin in PETG).
- Plate runs from 48 mm below the arm top to 42 mm above it, so the wall
  takes the tipping load over a longer lever.
- The straight triangle brace becomes one curved web from the plate to the
  arm, with a 6 mm fillet where the arm top meets the plate.
- The screw hole is counterbored, leaving 3 mm of plastic under the head
  (v1: 2 mm), so the existing screw loses only 1 mm of engagement.
- Prints ON ITS SIDE: the whole side profile lies on the bed, so every
  extrusion line runs along the arm and plate instead of across the joint.
  No supports. The screw hole is a teardrop, so it prints without supports.

Coordinates (as printed): x = out from the wall, y = up the wall, z = across
the hook (the bed is z = 0). Symmetric in z, so no mirroring is needed.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).parent.parent))  # shared helper lives in 3d/
from stl_export import export_part

# --- size --------------------------------------------------------------------
W = 30.0            # hook width across (print height); v1 = 26
PLATE_T = 6.0       # back plate thickness; v1 = 2
PLATE_TOP = 42.0    # above the arm top (y = 0)
PLATE_BOT = -48.0   # below the arm top
ARM_DEPTH = 13.0    # arm thickness at the tip (v1 = 12.5)
REACH = 94.0        # wall to arm tip

# pegs: same spacing as v1 (measured from the wall face), 11 mm tall
PEG_W = 8.0
PEG_H = 11.0
PEG_INNER_X = 36.0  # v1 inner peg started 30 mm out from a 2 mm plate (+4 for the thicker plate)
PEG_OUTER_X = REACH - PEG_W

# curved web from the plate to the arm underside
WEB_PLATE_Y = -40.0  # where it leaves the plate
WEB_ARM_X = 62.0     # where it meets the arm underside

ROOT_FILLET = 6.0
SMALL_FILLET = 2.0

# --- screw (existing anchor) ---------------------------------------------------
SCREW_Y = 28.0       # above the arm top
SCREW_HOLE_D = 5.0   # clears #8 and #10 / 4-5 mm screws
HEAD_D = 11.0        # counterbore for a pan/round head up to ~10 mm
SEAT_T = 3.0         # plastic left under the head


def profile() -> cq.Workplane:
    """Side profile (x out, y up), extruded across the hook in z."""
    T = PLATE_T
    r = ROOT_FILLET
    c = r / math.sqrt(2)
    pr = PEG_W / 2
    pt = PEG_H - pr  # where the peg's round top starts
    wp = (
        cq.Workplane("XY")
        .moveTo(0, PLATE_BOT + T / 2)
        .threePointArc((T / 2, PLATE_BOT), (T, PLATE_BOT + T / 2))
        .lineTo(T, WEB_PLATE_Y)
        .spline([(WEB_ARM_X, -ARM_DEPTH)], tangents=[(0, 1), (1, 0)], includeCurrent=True)
        .lineTo(REACH, -ARM_DEPTH)
        # outer peg
        .lineTo(REACH, pt)
        .threePointArc((PEG_OUTER_X + pr, PEG_H), (PEG_OUTER_X, pt))
        .lineTo(PEG_OUTER_X, 0)
        # inner peg
        .lineTo(PEG_INNER_X + PEG_W, 0)
        .lineTo(PEG_INNER_X + PEG_W, pt)
        .threePointArc((PEG_INNER_X + pr, PEG_H), (PEG_INNER_X, pt))
        .lineTo(PEG_INNER_X, 0)
        # arm top into the plate, with the root fillet
        .lineTo(T + r, 0)
        .threePointArc((T + r - c, r - c), (T, r))
        .lineTo(T, PLATE_TOP - T / 2)
        .threePointArc((T / 2, PLATE_TOP), (0, PLATE_TOP - T / 2))
        .close()
    )
    return wp.extrude(W)


def near(x, y, tol=0.01):
    """Edge selector: vertical (z) edges at profile point (x, y)."""
    def pick(objs):
        return [e for e in objs
                if abs(e.Center().x - x) < tol and abs(e.Center().y - y) < tol]
    return pick


def screw_cut() -> cq.Workplane:
    """Teardrop through-hole plus teardrop counterbore, axis along x.

    The point of each teardrop faces +z (up on the bed) so the top of the
    hole prints at 45 deg instead of as a flat bridge.
    """
    def teardrop(d, x0, length):
        rad = d / 2
        tip = rad * math.sqrt(2)
        circ = cq.Workplane("YZ", origin=(x0, 0, 0)).center(SCREW_Y, W / 2).circle(rad).extrude(length)
        tri = (cq.Workplane("YZ", origin=(x0, 0, 0)).center(SCREW_Y, W / 2)
               .polyline([(-rad / math.sqrt(2), rad / math.sqrt(2)), (0, tip),
                          (rad / math.sqrt(2), rad / math.sqrt(2)), (0, 0)]).close()
               .extrude(length))
        return circ.union(tri)

    hole = teardrop(SCREW_HOLE_D, -1, PLATE_T + 2)
    bore = teardrop(HEAD_D, SEAT_T, PLATE_T)
    return hole.union(bore)


def build() -> cq.Workplane:
    part = profile()
    # small fillets on the inside corners at the peg bases and the arm tip
    for (x, y) in [(PEG_OUTER_X, 0), (PEG_INNER_X + PEG_W, 0), (PEG_INNER_X, 0)]:
        part = part.edges("|Z").edges(cq.selectors.BoxSelector(
            (x - 0.1, y - 0.1, -1), (x + 0.1, y + 0.1, W + 1))).fillet(SMALL_FILLET)
    part = part.edges("|Z").edges(cq.selectors.BoxSelector(
        (REACH - 0.1, -ARM_DEPTH - 0.1, -1), (REACH + 0.1, -ARM_DEPTH + 0.1, W + 1))).fillet(SMALL_FILLET)
    # soften the long outer edges so it's comfortable and looks finished
    part = part.faces(">Z or <Z").edges().fillet(1.0)
    return part.cut(screw_cut())


if __name__ == "__main__":
    out = Path(__file__).parent / "bag_hook_v2"
    export_part(build(), out)
