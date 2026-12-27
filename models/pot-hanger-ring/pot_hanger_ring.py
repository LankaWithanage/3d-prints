"""Hanging ring for the blue/white ceramic pot (~178 mm wide, 2 kg).

The pot rounds in over its bottom few cm, so the ring wedges onto that curve.
Inner face is a cone (narrow at the bottom) so it seats along the curve.
Four rope grooves at 90 deg wrap the whole cross-section (top, outside,
bottom, inside) so each rope loops round the ring and can't slide.
Prints flat as modelled (z up = up when hanging), no supports.
"""
import sys
from pathlib import Path
import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from stl_export import export_part

ID_BOTTOM = 164.0   # inner diameter at the bottom face
ID_TOP = 174.0      # inner diameter at the top face (pot ~178 at 3 cm up)
OD = 196.0          # outer diameter
H = 12.0            # ring height
GROOVE_W = 6.0      # rope groove width (ropes up to ~5 mm)
GROOVE_D = 2.0      # groove depth into each face
EDGE_OUT = 2.0      # outer edge chamfers (top + bottom)
EDGE_IN = 1.2       # inner edge chamfers
EDGE_GROOVE = 0.6   # rope groove edge chamfers

# revolve the cross-section: inner cone, outer cylinder
r_ib, r_it, r_o = ID_BOTTOM / 2, ID_TOP / 2, OD / 2
# chamfers are built into the profile so they're clean all the way round
c_in_top = EDGE_IN * (r_it - r_ib) / H     # follow the cone at the inner edges
ring = (cq.Workplane("XZ")
        .polyline([(r_ib + EDGE_IN, 0), (r_o - EDGE_OUT, 0), (r_o, EDGE_OUT),
                   (r_o, H - EDGE_OUT), (r_o - EDGE_OUT, H), (r_it + EDGE_IN, H),
                   (r_it - c_in_top, H - EDGE_IN), (r_ib + c_in_top, EDGE_IN)]).close()
        .revolve(360, (0, 0, 0), (0, 1, 0)))

for ang in (0, 90, 180, 270):
    # a "U" channel around the cross-section = outer box minus the solid core
    outer = cq.Workplane("XY").box(r_o - r_ib + 2 * GROOVE_D + 4, GROOVE_W, H + 2 * GROOVE_D + 4) \
        .translate(((r_o + r_ib) / 2, 0, H / 2))
    core = cq.Workplane("XZ").polyline([
        (r_ib + GROOVE_D, GROOVE_D), (r_o - GROOVE_D, GROOVE_D),
        (r_o - GROOVE_D, H - GROOVE_D), (r_it + GROOVE_D, H - GROOVE_D)]).close() \
        .extrude(GROOVE_W / 2 + 1, both=True)
    cutter = outer.cut(core).rotate((0, 0, 0), (0, 0, 1), ang)
    ring = ring.cut(cutter)

# soften the groove edges (the only straight edges left on the part)
try:
    ring = ring.edges("not %CIRCLE").chamfer(EDGE_GROOVE)
except Exception as e:
    print("groove chamfer skipped:", e)

if __name__ == "__main__":
    export_part(ring, Path(__file__).with_name("pot_hanger_ring"))
