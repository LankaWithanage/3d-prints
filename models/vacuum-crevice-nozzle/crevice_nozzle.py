"""Narrow crevice nozzle for a vacuum hose. All sizes in mm.

Rebuilt in CadQuery from the outlines of my original Fusion 360 print (version 2).
"""
import sys
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from stl_export import export_part

HOSE_OD = 35.6      # outside of the wide end
HOSE_ID = 32.0      # inside of the wide end
SLEEVE = 31.75      # length of the straight wide end
TIP_OD = 7.2
TIP_ID = 5.6
CONE_END = 64.5     # height where the cone meets the thin tube
HEIGHT = 104.1


def build() -> cq.Workplane:
    throat = TIP_OD / 2 - 0.2
    profile = [(HOSE_ID / 2, 0), (HOSE_OD / 2, 0), (HOSE_OD / 2, SLEEVE), (TIP_OD / 2, CONE_END), (TIP_OD / 2, HEIGHT),
               (TIP_ID / 2, HEIGHT), (TIP_ID / 2, CONE_END), (throat, CONE_END - 4), (HOSE_ID / 2, SLEEVE - 0.35)]
    return cq.Workplane("XZ").polyline(profile).close().revolve(360, (0, 0, 0), (0, 1, 0))


if __name__ == "__main__":
    export_part(build(), Path(__file__).with_name("crevice_nozzle"))
