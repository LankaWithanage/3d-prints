"""Pegboard clip for digital calipers, minimum plastic.

Board: FZK metal pegboard, 1/4" (6.35 mm) round holes on a 1" (25.4 mm) grid,
thin steel sheet standing off the wall on folded edges.

In use (standard pegboard-hook layout):
- top: a peg through a hole, with a leg turning UP behind the sheet
- a thin strip runs down the board face to the hole one row below
- bottom: a stub in that hole, and a forked tab sticking straight out.
  The caliper hangs jaws-up: the beam drops into the open-front slot and the
  slider sits on the two arms.
To fit: tilt the bottom out, hook the leg up through a hole, swing the bottom
in until the stub drops into the hole below.

Prints exactly as it hangs: fork underside on the bed, strip rising. The fork
and stub are in the first layers, so the arms' load runs along the lines.
The peg overhangs 1.8 mm; the hook leg has a 45 deg underside. No supports.

Coordinates: x = across (symmetric), y = out from the board face (front face
at y = 0), z = up (bed at z = 0).
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).parent.parent))
from stl_export import export_part

# --- board ---------------------------------------------------------------
PITCH = 25.4        # hole spacing
HOLE = 6.35         # nominal hole
SHEET_GAP = 1.8     # peg length behind the face: fits sheet up to ~1.6 mm
# --- caliper (D, S, E measured) ---------------------------
SLOT_W = 21.0       # measured beam D = 20 mm (+1 slip); slider overhang S = 9.5
SLOT_BACK = 5.5     # slot starts this far out from the board (slider back clearance)
SLOT_DEPTH = 7.0    # beam thickness E = 5 measured, +2 so it drops in easily
# --- part ----------------------------------------------------------------
T = 3.4             # fork / peg / stub thickness (z)
PEG_W = 4.4         # 4.4 x 3.4 section: 5.6 mm diagonal in a 6.35 hole
ARM = 3.0           # arm width either side of the slot
STRIP_T = 2.5
STRIP_W = 6.0
LEG_T = 2.5         # hook leg behind the sheet
LEG_RISE = 6.0      # how far the leg reaches above the peg
STUB = 1.5          # how far the lower stub goes into its hole

W = SLOT_W + 2 * ARM
TAB_L = SLOT_BACK + SLOT_DEPTH
low_z = T / 2                  # lower hole centre
up_z = low_z + PITCH           # upper hole centre
top = up_z + T / 2             # strip top = peg top

# fork with open-front slot, rounded front corners, chamfered slot mouth
tab = (cq.Workplane("XY").center(0, TAB_L / 2).rect(W, TAB_L).extrude(T)
       .edges("|Z and >Y").fillet(1.5))
slot = (cq.Workplane("XY").center(0, SLOT_BACK + SLOT_DEPTH / 2 + 1)
        .rect(SLOT_W, SLOT_DEPTH + 2).extrude(T))
tab = tab.cut(slot).edges("|Z").edges(cq.selectors.BoxSelector(
    (-SLOT_W / 2 - 0.1, TAB_L - 0.1, -1), (SLOT_W / 2 + 0.1, TAB_L + 0.1, T + 1))).chamfer(0.8)

# strip up the board face, rounded top
strip = (cq.Workplane("XY").box(STRIP_W, STRIP_T, top, centered=(True, False, False))
         .edges("|Y and >Z").fillet(STRIP_W / 2 - 0.01))

# stub into the lower hole (on the bed)
stub = cq.Workplane("XY").box(PEG_W, STUB, T, centered=(True, False, False)).translate((0, -STUB, 0))

# peg through the upper hole + leg rising behind the sheet, 45 deg underside
peg = (cq.Workplane("XY").box(PEG_W, SHEET_GAP, T, centered=(True, False, False))
       .translate((0, -SHEET_GAP, up_z - T / 2)))
y0, y1 = -SHEET_GAP - LEG_T, -SHEET_GAP
zb, zt = up_z - T / 2, up_z + T / 2 + LEG_RISE
leg = (cq.Workplane("YZ").polyline([(y1, zb), (y1, zt - 1), (y1 - 1, zt), (y0, zt),
                                     (y0, zb + LEG_T)]).close()
       .extrude(PEG_W / 2, both=True))

part = tab.union(strip).union(stub).union(peg).union(leg)

if __name__ == "__main__":
    export_part(part, Path(__file__).with_name("caliper_clip"))
