"""Print-in-place clearance test: six captive spinners with gaps from 0.15 to 0.40 mm.

Each rotor has a 45-degree double-cone bulge that traps it inside its block,
so the whole thing prints without supports. After printing, turn each rotor
with a 4 mm Allen key in its hex socket: the smallest gap that spins freely is
the clearance to design print-in-place parts with.

v2: hex socket replaces the screwdriver slot (v1 slots chewed up before the
rotors broke free); gaps re-spread around the likely result (0.10 dropped,
0.35 added). v1 files are kept as clearance_test.* for reference.

The gap is applied normal to every surface, including the first layer, so the
result also shows how much elephant's foot the printer/slicer produces.
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).parent.parent))  # shared helper lives in 3d/
from stl_export import export_part

GAPS = [0.15, 0.20, 0.25, 0.30, 0.35, 0.40]

BLOCK = 22.0       # stator block footprint (square)
BLOCK_H = 10.0     # stator height
R_SHAFT = 5.0      # rotor shaft radius
BULGE = 2.5        # how far the 45-degree bulge sticks out past the shaft
FLAT = 1.5         # height of the vertical band at the bulge's widest point
ROTOR_H = 13.0     # rotor sticks 3 mm above the block so it can be gripped
HEX_AF = 4.0       # Allen key size (across flats)
HEX_CLEAR = 0.3    # socket clearance so the key slides in
HEX_D = 5.0        # socket depth from the rotor top
LABEL_D = 0.6      # engraving depth of the gap label


def rotor_profile(g: float = 0.0) -> cq.Workplane:
    """Half cross-section of the rotor in the XZ plane (X = radius), grown by `g` normal to its surface.

    Vertical edges move out by g; the 45-degree cone edges move out by g along
    their normal, which shifts their corners up/down by k = g*(sqrt2 - 1).
    """
    k = g * (2 ** 0.5 - 1)
    r, rb = R_SHAFT + g, R_SHAFT + BULGE + g
    z1 = BULGE                 # top of lower cone
    z2 = z1 + FLAT             # bottom of upper cone
    z3 = z2 + BULGE            # back to shaft radius
    pts = [
        (0, -1),               # start below the bed so the cut clears z=0 cleanly
        (r, -1),
        (r, -k),
        (rb, z1 - k),
        (rb, z2 + k),
        (r, z3 + k),
        (r, ROTOR_H + 1),
        (0, ROTOR_H + 1),
    ]
    return cq.Workplane("XZ").polyline(pts).close()


def rotor() -> cq.Workplane:
    body = rotor_profile().revolve(360, (0, 0, 0), (0, 1, 0))
    body = body.intersect(cq.Workplane("XY").box(30, 30, ROTOR_H, centered=(True, True, False)))
    af = HEX_AF + HEX_CLEAR
    socket = (cq.Workplane("XY").workplane(offset=ROTOR_H - HEX_D)
              .polygon(6, af / (3 ** 0.5 / 2)).extrude(HEX_D + 1))  # polygon() takes the corner-to-corner diameter
    return body.cut(socket)


def stator(gap: float) -> cq.Workplane:
    block = cq.Workplane("XY").box(BLOCK, BLOCK, BLOCK_H, centered=(True, True, False))
    hole = rotor_profile(gap).revolve(360, (0, 0, 0), (0, 1, 0))
    block = block.cut(hole)
    label = f"{gap * 100:.0f}"  # 0.15 mm -> "15"
    text = (cq.Workplane("XY").workplane(offset=BLOCK_H - LABEL_D)
            .center(0, -(R_SHAFT + BULGE + BLOCK / 2) / 2 - 0.3)
            .text(label, 3.2, LABEL_D + 1, kind="bold", halign="center", valign="center"))
    return block.cut(text)


def build() -> cq.Workplane:
    part = cq.Workplane("XY")
    r = rotor()
    for i, gap in enumerate(GAPS):
        x = i * BLOCK
        part = part.union(stator(gap).translate((x, 0, 0)))
        part = part.add(r.translate((x, 0, 0)))  # separate solid, not fused
    return part


if __name__ == "__main__":
    out = Path(__file__).parent
    part = build()
    compound = cq.Workplane("XY").add(cq.Compound.makeCompound([s for s in part.solids().vals()]))
    print(f"solids: {len(part.solids().vals())} (expect {len(GAPS) + 1}: 1 joined stator row + {len(GAPS)} rotors)")
    export_part(compound, out / "clearance_test_v2")
