"""Soap dispenser base cup: a fluted PETG cup that hides the rusty base ring.

Dispenser (fluted glass bottle on a rusty metal/cork base ring, measured):
- Base ring OD 70.3 mm (B), ring height 12.1 mm (C). Glass is ~121 mm tall.
- Flute-tip width of the glass (A) couldn't be measured; the glass sits inside the ring,
  so the bore is sized from the ring only.

Design:
- Style A "fluted": outside V ribs that carry the glass flutes down (FLUTES around).
- Cup rises RISE (3 mm) above the top of the ring.
- Sink use -> PETG. The ring stands on STANDOFF radial ribs so water doesn't pool under
  it; DRAIN holes between the ribs, each with an underside groove to the outside edge so
  water gets out even though the cup sits flat on the counter.
- Bore clearance 0.40 per side (vertical slip fit from the printer tuning).

Print: upright (floor on the bed), no supports. Underside grooves are short 3 mm bridges.
PETG recommended.
"""
import math
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).parent.parent))  # shared helper lives in 3d/
from stl_export import export_part

# --- dispenser ---------------------------------------------------------------
RING_D = float(sys.argv[1]) if len(sys.argv) > 1 else 70.3   # B; pass another ring OD to make a variant
RING_H = 12.1          # C

# --- cup ---------------------------------------------------------------------
CLEAR = 0.40           # per side, vertical slip
RISE = 3.0             # E: above the ring top
FLOOR = 2.0
STANDOFF = 0.8         # radial ribs the ring sits on
N_RIBS = 6
RIB_W = 3.0
WALL = 1.6             # solid wall at the flute valleys
FLUTE_DEPTH = 1.6      # valley -> tip (glass flutes are deep V)
FLUTES = 21            # matches the glass flutes
HOLE_D = 5.0
HOLE_R = 26.0
GROOVE_W = 3.0
GROOVE_D = 1.0
LEAD_IN = 0.8          # inner top chamfer

r_bore = RING_D / 2 + CLEAR
r_valley = r_bore + WALL
r_tip = r_valley + FLUTE_DEPTH
HEIGHT = FLOOR + STANDOFF + RING_H + RISE

# outer fluted body (V ribs)
pts = []
for i in range(FLUTES * 2):
    a = math.pi * i / FLUTES
    r = r_tip if i % 2 == 0 else r_valley
    pts.append((r * math.cos(a), r * math.sin(a)))
cup = cq.Workplane("XY").polyline(pts).close().extrude(HEIGHT)

# bore + lead-in chamfer
cup = cup.cut(cq.Workplane("XY").workplane(offset=FLOOR).circle(r_bore).extrude(HEIGHT))
cup = cup.cut(cq.Workplane("XY").workplane(offset=HEIGHT - LEAD_IN)
              .circle(r_bore).workplane(offset=LEAD_IN).circle(r_bore + LEAD_IN).loft())

# standoff ribs on the floor
for k in range(N_RIBS):
    a = 360 / N_RIBS * k
    rib = (cq.Workplane("XY").workplane(offset=FLOOR)
           .center((8 + r_bore - 1.5) / 2, 0).rect(r_bore - 1.5 - 8, RIB_W).extrude(STANDOFF)
           .rotate((0, 0, 0), (0, 0, 1), a))
    cup = cup.union(rib)

# drain holes between ribs + underside grooves out to the edge
for k in range(N_RIBS):
    a = 360 / N_RIBS * (k + 0.5)
    hole = cq.Workplane("XY").center(HOLE_R, 0).circle(HOLE_D / 2).extrude(FLOOR) \
        .rotate((0, 0, 0), (0, 0, 1), a)
    groove = cq.Workplane("XY").center((HOLE_R + r_tip + 2) / 2, 0) \
        .rect(r_tip + 2 - HOLE_R, GROOVE_W).extrude(GROOVE_D) \
        .rotate((0, 0, 0), (0, 0, 1), a)
    cup = cup.cut(hole).cut(groove)

if __name__ == "__main__":
    here = Path(__file__).parent
    name = "soap_base_cup" if RING_D == 70.3 else f"soap_base_cup_{RING_D:g}".replace(".", "p")
    mesh = export_part(cup, here / name)
    print(f"bore {2 * r_bore:.1f}, OD tips {2 * r_tip:.1f}, height {HEIGHT:.1f}, "
          f"ring top at {FLOOR + STANDOFF + RING_H:.1f}; PETG ~{mesh.volume / 1000 * 1.27:.1f} g")
