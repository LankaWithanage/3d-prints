"""Export a CadQuery part to a clean STL (for Cura) and STEP (for Fusion 360)."""
from pathlib import Path

import cadquery as cq
import trimesh

# Elegoo Neptune 4 Pro build volume (X, Y, Z) in mm
BUILD_VOLUME = (225.0, 225.0, 265.0)


def export_part(part: cq.Workplane, path: str | Path, tolerance: float = 0.01) -> trimesh.Trimesh:
    """Write <path>.stl and <path>.step; returns the cleaned mesh.

    CadQuery's tessellation leaves degenerate triangles where fillets meet,
    so the STL is cleaned with trimesh to make it watertight.
    """
    path = Path(path).with_suffix("")
    path.parent.mkdir(parents=True, exist_ok=True)

    cq.exporters.export(part, str(path.with_suffix(".step")))

    raw = path.with_suffix(".stl")
    cq.exporters.export(part, str(raw), tolerance=tolerance, angularTolerance=0.1)
    mesh = trimesh.load(raw, process=True, validate=True)
    mesh.merge_vertices()
    mesh.update_faces(mesh.nondegenerate_faces())
    mesh.update_faces(mesh.unique_faces())
    mesh.remove_unreferenced_vertices()
    trimesh.repair.fix_normals(mesh)
    mesh.export(raw)

    print(f"{path.name}: watertight={mesh.is_watertight} "
          f"size={mesh.extents.round(2).tolist()} mm volume={mesh.volume:.1f} mm^3")
    check_fits(mesh)
    return mesh


def check_fits(mesh: trimesh.Trimesh) -> bool:
    """Warn if the part won't fit the bed as modelled (rotating it about Z is allowed)."""
    x, y, z = mesh.extents
    bx, by, bz = BUILD_VOLUME
    fits_xy = (x <= bx and y <= by) or (y <= bx and x <= by)
    if fits_xy and z <= bz:
        print(f"fits Neptune 4 Pro ({bx:.0f}x{by:.0f}x{bz:.0f} mm)")
        return True
    # long thin parts can still fit turned 45 degrees on the square bed
    if z <= bz and (x + y) / 2 ** 0.5 <= min(bx, by):
        print(f"fits Neptune 4 Pro only DIAGONALLY - rotate it 45 deg in the slicer")
        return True
    print(f"WARNING: {x:.1f}x{y:.1f}x{z:.1f} mm exceeds Neptune 4 Pro build volume "
          f"{bx:.0f}x{by:.0f}x{bz:.0f} mm - reorient or split the part")
    return False
