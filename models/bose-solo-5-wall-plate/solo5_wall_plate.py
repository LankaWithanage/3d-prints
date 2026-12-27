"""Bose Solo 5 wall plate: a slim keyhole plate the bar's own two back screws hang on.

Soundbar (Bose Solo 5, measured):
- Two pan-head screws thread into a raised strip on the back of the bar (screws adjust).
- A = 145.6 mm screw centre-to-centre, B = 8.3 mm head, C = 4.7 mm shank.
- Gap from the strip to the underside of the head = 4 mm. Strip width F = 25 mm.
- Bar ~1.6 kg. Drywall, no stud: 2 x 70 lb anchors with #8 screws.

Design:
- Keyholes: the head goes into the round entry hole and the bar drops DOWN, so the narrow
  slot is below the entry hole. LIP (3 mm) sits in the 4 mm gap; tighten the screws to snug.
- A head pocket behind the lip, open on the wall side, so nothing hangs in the air.
- Two #8 countersunk holes above the screw line for the anchors.
- Edge notches mark the seated screw line (Y = 0); a top notch marks the centre.
- Print orientation is modelled directly: Z = 0 is the FRONT face (on the bed), Z+ is
  the wall side. No overhangs except 45 deg countersink and chamfer. PETG.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).parent.parent))  # shared helper lives in 3d/
from stl_export import export_part

# --- soundbar screws ---------------------------------------------------------
SPACING = 145.6        # A
HEAD_D = 8.3           # B
SHANK_D = 4.7          # C
GAP = 4.0              # strip -> underside of head

# --- plate -------------------------------------------------------------------
LIP = 3.0              # front skin the heads hook behind (< GAP)
POCKET = 6.0           # head space behind the lip (head ~3.5 + room to back the screw out)
T = LIP + POCKET       # 9 mm total
L = 185.0
Y_BOT, Y_TOP = -16.0, 26.0     # plate spans this in Y; seated shank at Y = 0
CORNER_R = 5.0
CHAMFER = 1.0          # front edges

ENTRY_D = HEAD_D + 1.0         # 9.3
SLOT_W = SHANK_D + 0.8         # 5.5
DROP = 10.0                    # entry centre is this far above the seated position
POCKET_W = HEAD_D + 1.4        # 9.7, head travels down inside this

# --- anchors (#8 flat head) --------------------------------------------------
ANCHOR_X = 35.0
ANCHOR_Y = 13.0
SCREW_CLEAR = 4.6
CSK_D = 9.0                    # 90 deg countersink on the front face

NOTCH = 1.5


def build_plate(length=L, xs=(-SPACING / 2, SPACING / 2), anchors=True, notches=True,
                y_bot=Y_BOT, y_top=Y_TOP):
    h = y_top - y_bot
    plate = (cq.Workplane("XY")
             .center(0, (y_top + y_bot) / 2)
             .rect(length, h).extrude(T)
             .edges("|Z").fillet(CORNER_R)
             .faces("<Z").edges().chamfer(CHAMFER))

    for x in xs:
        # through-cut in the lip: entry hole + slot down to the seated position
        lip_cut = (cq.Workplane("XY").center(x, DROP).circle(ENTRY_D / 2).extrude(T)
                   .union(cq.Workplane("XY").center(x, DROP / 2)
                          .slot2D(DROP + SLOT_W, SLOT_W, angle=90).extrude(T)))
        # head pocket behind the lip, open to the wall (Z = LIP .. T)
        pocket = (cq.Workplane("XY").workplane(offset=LIP).center(x, DROP / 2)
                  .slot2D(DROP + POCKET_W, POCKET_W, angle=90).extrude(POCKET))
        plate = plate.cut(lip_cut).cut(pocket)

    if anchors:
        for x in (-ANCHOR_X, ANCHOR_X):
            hole = cq.Workplane("XY").center(x, ANCHOR_Y).circle(SCREW_CLEAR / 2).extrude(T)
            csk = cq.Solid.makeCone(CSK_D / 2, 0, CSK_D / 2,
                                    pnt=cq.Vector(x, ANCHOR_Y, 0), dir=cq.Vector(0, 0, 1))
            plate = plate.cut(hole).cut(cq.Workplane().add(csk))

    if notches:
        # V notches through the full thickness: ends at the seated screw line, top at centre
        def vnotch(px, py, ang):
            tri = (cq.Workplane("XY").center(px, py)
                   .polyline([(0, -NOTCH), (2 * NOTCH, 0), (0, NOTCH)]).close().extrude(T)
                   .rotate((px, py, 0), (px, py, 1), ang))
            return tri
        plate = (plate.cut(vnotch(-length / 2, 0, 0))
                      .cut(vnotch(length / 2, 0, 180))
                      .cut(vnotch(0, y_top, -90)))
    return plate


plate = build_plate()
# Fit test: one keyhole, same lip/pocket, prints in a few minutes
coupon = build_plate(length=24, xs=(0,), anchors=False, notches=False, y_bot=-8, y_top=22)

if __name__ == "__main__":
    here = Path(__file__).parent
    m = export_part(plate, here / "solo5_wall_plate")
    export_part(coupon, here / "solo5_keyhole_test")
    print(f"plate {L} x {Y_TOP - Y_BOT} x {T} mm; PETG ~{m.volume / 1000 * 1.27:.1f} g")
