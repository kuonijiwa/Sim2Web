"""Engineering-oriented geometry: exterior surfaces, excavation boundary, sections.

All functions take and return PyVista datasets and never renumber the source
identifiers attached by :func:`sim2web.fields.attach_source_ids`.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pyvista as pv
import vtk
from scipy.spatial import KDTree
from vtk.util.numpy_support import vtk_to_numpy

REGION = "_sim2web_region"


@dataclass
class SolidPartition:
    """The retained solid, its void complement and its group decomposition."""

    solid: pv.UnstructuredGrid
    void: pv.UnstructuredGrid
    group_codes: np.ndarray | None
    group_values: list
    blocks: list  # per-group sub-meshes (unaveraged)


def partition(mesh, void_mask: np.ndarray, group_array: str | None, constant_fallback: str = "") -> SolidPartition:
    solid = mesh.extract_cells(~void_mask)
    void = mesh.extract_cells(void_mask)
    if group_array:
        codes = np.asarray(solid.cell_data[group_array])
    elif constant_fallback:
        # v0.1 Case C behaviour, kept only for byte-level regression.  The dtype
        # is fixed so the output no longer depends on the platform's C long.
        solid.cell_data[constant_fallback] = np.zeros(solid.n_cells, dtype=np.int32)
        codes = np.asarray(solid.cell_data[constant_fallback])
    else:
        codes = None
    values = list(np.unique(codes)) if codes is not None else [None]
    blocks = []
    for value in values:
        block = solid if codes is None else solid.extract_cells(codes == value)
        if block.n_cells > 0:
            blocks.append(block)
    return SolidPartition(solid, void, codes, values, blocks)


def with_display_points(mesh):
    """Cell-to-point averages for display; cell arrays are passed unchanged."""
    return mesh.cell_data_to_point_data(pass_cell_data=True)


def excavation_boundary(display_solid, void, tolerance: float):
    """Solid-side faces in contact with the void region.

    Candidate vertices are solid-surface vertices within ``tolerance`` of a
    void-surface vertex; the faces incident to them are kept.  The result keeps
    ``Source_Cell_ID`` of the solid cell that owns each face.
    """
    if void.n_cells == 0:
        return None
    solid_surf = display_solid.extract_surface()
    void_surf = void.extract_surface()
    distances, _ = KDTree(void_surf.points).query(solid_surf.points)
    return solid_surf.extract_points(distances < tolerance).extract_surface().clean()


def inner_boundary(display_solid, tolerance: float):
    """Boundary faces of the solid that do not lie on a bounding-box plane.

    For an export in which excavated zones were deleted, these are the
    excavation walls and floor.  A face is on a plane of the bounding box when
    all its vertices are within ``tolerance`` of that plane.
    """
    surface = display_solid.extract_surface()
    if surface.n_cells == 0:
        return None
    offsets, conn = polygons(surface)
    pts = np.asarray(surface.points, dtype=np.float64)
    b = np.asarray(display_solid.bounds, dtype=np.float64)
    on_plane = np.zeros(surface.n_cells, dtype=bool)
    sizes = np.diff(offsets)
    owner = np.repeat(np.arange(surface.n_cells), sizes)
    for axis in range(3):
        for bound in (b[2 * axis], b[2 * axis + 1]):
            near = np.abs(pts[conn, axis] - bound) <= tolerance
            all_near = np.bincount(owner, weights=near, minlength=surface.n_cells) == sizes
            on_plane |= all_near
    inner = surface.extract_cells(np.flatnonzero(~on_plane))
    if inner.n_cells == 0:
        return None
    return inner.extract_surface(pass_pointid=False, pass_cellid=False).clean()


def exterior_surface(part: SolidPartition, split_by_group: bool):
    """Exterior surface; with groups, internal group boundaries are retained."""
    if not split_by_group or part.group_codes is None:
        return with_display_points(part.solid).extract_surface()
    pieces = [with_display_points(block).extract_surface() for block in part.blocks]
    return pv.merge(pieces, merge_points=False)


def polygons(poly) -> tuple[np.ndarray, np.ndarray]:
    """``(offsets, connectivity)`` of the polygon cells of a PolyData."""
    cells = poly.GetPolys()
    return (vtk_to_numpy(cells.GetOffsetsArray()).astype(np.int64),
            vtk_to_numpy(cells.GetConnectivityArray()).astype(np.int64))


def _location_ids(points: np.ndarray, quantum: float) -> np.ndarray:
    q = np.round(np.asarray(points, dtype=np.float64) / quantum).astype(np.int64)
    _, ids = np.unique(q, axis=0, return_inverse=True)
    return ids.ravel()


def coincident_faces(surface, quantum: float | None = None) -> np.ndarray:
    """Boolean mask of faces whose vertex set coincides with another face.

    In a block model these are block-to-block contact faces: interior to the
    solid, but exposed by surface extraction because the blocks share no nodes.
    """
    offsets, conn = polygons(surface)
    if quantum is None:
        ids = np.unique(np.asarray(surface.points), axis=0, return_inverse=True)[1].ravel()
    else:
        ids = _location_ids(surface.points, quantum)
    loc = ids[conn]
    sizes = np.diff(offsets)
    width = int(sizes.max()) if sizes.size else 0
    keys = np.full((len(sizes), width), -1, dtype=np.int64)
    col = np.arange(len(conn)) - np.repeat(offsets[:-1], sizes)
    keys[np.repeat(np.arange(len(sizes)), sizes), col] = loc
    # A duplicate on the same side is not an internal interface. Opposite
    # winding reverses the two neighbours of the smallest vertex in the cycle.
    pivot = np.argmin(np.where(keys < 0, len(surface.points), keys), axis=1)
    rows = np.arange(len(sizes))
    clockwise = keys[rows, (pivot + 1) % sizes] > keys[rows, (pivot - 1) % sizes]
    keys.sort(axis=1)
    _, inverse, counts = np.unique(keys, axis=0, return_inverse=True, return_counts=True)
    groups = inverse.ravel()
    forward = np.bincount(groups, weights=clockwise)
    return (forward[groups] > 0) & (forward[groups] < counts[groups])


def contact_gap(bounds, configured=None):
    """Absolute distance in model units, scaled to the original stage bounds."""
    b = np.asarray(bounds, dtype=float)
    return configured if configured is not None else 1e-6 * float(np.linalg.norm(b[1::2] - b[0::2]))


def _clip_polygon(vertices, signed):
    """Clip a convex polygon by signed distances to a half-space boundary."""
    if len(vertices) == 0 or np.all(signed < 0):
        return vertices[:0]
    if np.all(signed >= 0):
        return vertices
    kept = []
    for j, b in enumerate(vertices):
        a, da, db = vertices[j - 1], signed[j - 1], signed[j]
        if (da < 0) != (db < 0):
            kept.append(a + (b - a) * (da / (da - db)))
        if db >= 0:
            kept.append(b)
    return np.asarray(kept)


def _subtract_convex(polygon, cover):
    """Partition the portion of a convex polygon outside a CCW convex cover."""
    outside = []
    for a, b in zip(cover, np.roll(cover, -1, axis=0)):
        if not len(polygon):
            break
        edge = b - a
        if not np.any(edge):
            continue
        delta = polygon - a
        signed = edge[0] * delta[:, 1] - edge[1] * delta[:, 0]
        if np.any(signed < 0):
            piece = _clip_polygon(polygon, -signed)
            if len(piece) >= 3:
                outside.append(piece)
        polygon = _clip_polygon(polygon, signed)
    return outside


def _twice_area(poly):
    return float(np.dot(poly[:, 0], np.roll(poly[:, 1], -1)) -
                 np.dot(poly[:, 1], np.roll(poly[:, 0], -1)))


def _covered_by_one_triangle(source, target, target_normals, source_owners, target_owners, gap):
    """Batch-certify complete coverage by a single opposing triangle.

    Both barycentric coordinates and plane distance are affine over the
    source triangle. Testing its three corners suffices. The centroid tree
    only selects candidates; a failed fast test goes through polygon clipping.
    """
    tree = KDTree(target.mean(axis=1))
    certified = np.zeros(len(source), dtype=bool)
    for start in range(0, len(source), 8192):
        corners = source[start:start + 8192]
        normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
        length = np.linalg.norm(normal, axis=1)
        normal /= np.where(length > 0, length, 1.)[:, None]
        _, near = tree.query(corners.mean(axis=1), k=list(range(1, min(6, len(target)) + 1)))
        passed = certified[start:start + len(corners)]
        for col in near.T:
            face = target[col]
            n = target_normals[col]
            denominator = np.einsum("ij,ij->i", normal, n)
            offset = np.einsum("ijk,ik->ij", face[:, :1] - corners, n)
            offset /= np.where(denominator != 0, denominator, 1.)[:, None]
            other_cell = source_owners[start:start + len(corners)] != target_owners[col]
            good = other_cell & (denominator < 0) & (np.max(np.abs(offset), axis=1) < gap)
            hit = corners + offset[:, :, None] * normal[:, None]
            floor = -1e-13 * np.einsum("ij,ij->i", n, n)
            for i in range(3):
                side = face[:, (i + 1) % 3] - face[:, i]
                cross = np.cross(side[:, None], hit - face[:, i:i + 1])
                good &= (np.einsum("ijk,ik->ij", cross, n) >= floor[:, None]).all(axis=1)
            passed |= good
    return certified


def _covered_samples(surface, shell, candidates, gap, surface_owners):
    """Confirm full projected coverage of every candidate triangle within the gap.

    A contact can span multiple nonconforming neighbours. Subtract their
    slab-clipped projections from the source triangle; a finite uncovered
    patch keeps the entire source face. No geometry is clipped for publication.
    """
    result = candidates.copy()
    subset = surface.copy(deep=False)
    subset.cell_data["_candidate_face"] = np.arange(surface.n_cells)
    src = subset.extract_cells(candidates).extract_surface().triangulate()
    src_face = np.asarray(src.cell_data["_candidate_face"])
    target = shell.triangulate()
    tri = np.asarray(target.points, dtype=float)[target.faces.reshape(-1, 4)[:, 1:]]
    lo, hi = tri.min(axis=1), tri.max(axis=1)
    normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    locator = vtk.vtkStaticCellLocator()
    locator.SetDataSet(target)
    locator.BuildLocator()
    ids = vtk.vtkIdList()
    src_tri = np.asarray(src.points, dtype=float)[src.faces.reshape(-1, 4)[:, 1:]]
    target_owners = np.asarray(target.cell_data["_contact_owner"])
    certified = _covered_by_one_triangle(src_tri, tri, normals, surface_owners[src_face], target_owners, gap)
    for face, corners in zip(src_face[~certified], src_tri[~certified]):
        if not result[face]:
            continue
        ab, ac = corners[1:] - corners[0]
        normal = np.cross(ab, ac)
        area2 = np.linalg.norm(normal)
        if not area2:
            result[face] = False
            continue
        normal /= area2
        u = ab / np.linalg.norm(ab)
        basis = np.column_stack((u, np.cross(normal, u), normal))
        small, large = corners.min(axis=0) - gap, corners.max(axis=0) + gap
        ids.Reset()
        locator.FindCellsWithinBounds(np.column_stack((small, large)).ravel(), ids)
        group = np.fromiter((ids.GetId(j) for j in range(ids.GetNumberOfIds())), dtype=int)
        select = ((lo[group] <= large).all(axis=1) & (hi[group] >= small).all(axis=1)
                  & (target_owners[group] != surface_owners[face])
                  & ((normals[group] @ normal) < 0))
        remaining = [((corners - corners[0]) @ basis)[:, :2]]
        for xyz in tri[group[select]]:
            local = (xyz - corners[0]) @ basis
            if np.min(local[:, 2]) >= gap or np.max(local[:, 2]) <= -gap:
                continue
            clip = _clip_polygon(local, gap - local[:, 2])
            clip = _clip_polygon(clip, gap + clip[:, 2]) if len(clip) else clip
            if len(clip) < 3:
                continue
            cover = clip[:, :2]
            signed_area = _twice_area(cover)
            if not signed_area:
                continue
            if signed_area < 0:
                cover = cover[::-1]
            remaining = [piece for poly in remaining for piece in _subtract_convex(poly, cover)
                         if abs(_twice_area(piece)) > area2 * 1e-12]
            if not remaining:
                break
        if sum(abs(_twice_area(poly)) for poly in remaining) > area2 * 1e-10:
            result[face] = False
    return result


def enclosed_faces(surface, solid, gap_tolerance=None, candidates=None, *, coverage="full"):
    """Test for an opposing solid boundary within a short outward normal segment.

    The centroid and each centroid-to-corner midpoint must all meet an opposing
    face. Exact-coordinate duplicates have already been handled separately.
    Intersecting the boundary avoids jumping across a thin neighbouring cell.
    """
    gap = contact_gap(solid.bounds, gap_tolerance)
    mask = np.zeros(surface.n_cells, dtype=bool)
    faces = np.arange(surface.n_cells) if candidates is None else np.flatnonzero(candidates)
    if not faces.size or gap <= 0:
        return mask
    shell = solid.extract_surface(pass_pointid=False, pass_cellid=True)
    if "VTU_Cell_ID" in surface.cell_data and "VTU_Cell_ID" in shell.cell_data:
        owner_key = "VTU_Cell_ID"
    elif "Source_Cell_ID" in surface.cell_data and "Source_Cell_ID" in shell.cell_data:
        owner_key = "Source_Cell_ID"
    elif "vtkOriginalCellIds" in surface.cell_data:
        owner_key = "vtkOriginalCellIds"
    else:
        # Without parent-cell provenance a thin cell could cover its own face.
        return mask
    surface_owners = np.asarray(surface.cell_data[owner_key])
    target_owners = np.asarray(shell.cell_data[owner_key])
    shell.cell_data["_contact_owner"] = target_owners
    def normals(poly):
        return np.asarray(poly.compute_normals(cell_normals=True, point_normals=False,
                          consistent_normals=False, auto_orient_normals=False).cell_data["Normals"], dtype=float)
    target_normals = normals(shell)
    directions = normals(surface)
    locator = vtk.vtkStaticCellLocator()
    locator.SetDataSet(shell)
    locator.BuildLocator()
    hits = vtk.vtkPoints()
    hits.SetDataTypeToDouble()
    ids = vtk.vtkIdList()
    offsets, conn = polygons(surface)
    points = np.asarray(surface.points, dtype=float)
    # Account only for roundoff in the distance subtraction, never enlarge the gap.
    eps = min(gap * 1e-5, 32 * np.finfo(float).eps * max(1., np.max(np.abs(solid.bounds))))
    for face in faces:
        normal = directions[face]
        corners = points[conn[offsets[face]:offsets[face + 1]]]
        centre = corners.mean(axis=0)
        for sample in np.vstack((centre, (centre + corners) * 0.5)):
            hits.Reset()
            ids.Reset()
            locator.IntersectWithLine(sample - eps * normal, sample + gap * normal,
                                      0., hits, ids)
            for k in range(ids.GetNumberOfIds()):
                hit = ids.GetId(k)
                if target_owners[hit] == surface_owners[face] or np.dot(normal, target_normals[hit]) >= 0:
                    continue
                distance = np.dot(np.asarray(hits.GetPoint(k)) - sample, normal)
                if -eps <= distance < gap - eps:
                    break
            else:
                break
        else:
            mask[face] = True
    if coverage == "full" and mask.any():
        return _covered_samples(surface, shell, mask, gap, surface_owners)
    return mask


def split_internal_faces(surface, solid=None, method: str = "geometric", gap_tolerance=None, *, coverage="full"):
    """Split exact vertex matches and geometrically confirmed opposing contacts."""
    if coverage not in ("full", "sampled"):
        raise ValueError("coverage must be full or sampled")
    mask = coincident_faces(surface)
    if method == "geometric" and solid is not None:
        mask |= enclosed_faces(surface, solid, gap_tolerance, candidates=~mask, coverage=coverage)
    if not mask.any():  # nothing to remove: return the surface untouched
        return surface, None, 0
    outer = surface.extract_cells(np.flatnonzero(~mask)).extract_surface(pass_pointid=False, pass_cellid=False)
    internal = surface.extract_cells(np.flatnonzero(mask)).extract_surface(pass_pointid=False, pass_cellid=False)
    return outer, internal, int(mask.sum())


def count_regions(mesh) -> int:
    """Number of connected mesh regions (cells linked through shared points)."""
    return int(_regions_in_input_order(mesh).max() + 1) if mesh.n_cells else 0


def label_regions(mesh) -> int:
    """Attach connected-region numbers (e.g. 3DEC blocks) as a helper cell array."""
    mesh.cell_data[REGION] = _regions_in_input_order(mesh)
    return int(mesh.cell_data[REGION].max() + 1) if mesh.n_cells else 0


def _regions_in_input_order(mesh) -> np.ndarray:
    flt = vtk.vtkConnectivityFilter()
    flt.SetInputData(mesh)
    flt.SetExtractionModeToAllRegions()
    flt.ColorRegionsOn()
    ids = vtk.vtkIdFilter()
    ids.SetInputData(mesh)
    ids.SetCellIdsArrayName("_cid")
    ids.PointIdsOff()
    ids.Update()
    flt.SetInputData(ids.GetOutput())
    flt.Update()
    out = pv.wrap(flt.GetOutput())
    region = np.empty(mesh.n_cells, dtype=np.int64)
    region[np.asarray(out.cell_data["_cid"])] = np.asarray(out.cell_data["RegionId"])
    return region


# --------------------------------------------------------------------------- #
# Sections
# --------------------------------------------------------------------------- #
def section_positions(bounds, cfg_sections) -> dict[str, np.ndarray]:
    """Axis-aligned section positions for the configured placement rule."""
    axis_bounds = {"x": (bounds[0], bounds[1]), "y": (bounds[2], bounds[3]), "z": (bounds[4], bounds[5])}
    out: dict[str, np.ndarray] = {}
    step = cfg_sections.spacing
    for axis in ("x", "y", "z"):
        if axis not in cfg_sections.axes:
            continue
        lo, hi = axis_bounds[axis]
        extra = cfg_sections.positions.get(axis, [])
        if cfg_sections.placement == "explicit":
            locs = np.unique(np.asarray(extra, dtype=float))
        elif cfg_sections.placement == "integer_grid":
            locs = np.arange(int(lo), int(hi), step)
            if extra:
                locs = np.unique(np.concatenate((locs, extra)))
        else:  # interior
            span = hi - lo
            if span <= 0:
                locs = np.array([])
            else:
                local = step if span > step * 2 else max(span / 10.0, 0.1)
                locs = np.arange(lo + local, hi, local)
            if extra:
                locs = np.unique(np.concatenate((locs, extra)))
        out[axis] = locs
    return out


def _origin(axis, value):
    return [value if axis == "x" else 0, value if axis == "y" else 0, value if axis == "z" else 0]


def section_whole(display_solid, axis: str, value, min_points: int):
    """Section of one (already averaged) solid; ``None`` if too small."""
    cut = display_solid.slice(normal=axis, origin=_origin(axis, value))
    if cut.n_points > min_points and cut.n_cells > 0:
        return cut.clean()
    return None


def section_per_group(display_blocks, axis: str, value, min_points: int):
    """Section of each group separately, merged without welding group seams."""
    parts = []
    for block in display_blocks:
        cut = block.slice(normal=axis, origin=_origin(axis, value))
        if cut.n_points > min_points and cut.n_cells > 0:
            parts.append(cut)
    if not parts:
        return None
    return pv.merge(parts, merge_points=False).clean()


def section_discontinuous(display_solid, axis: str, value, min_points: int, coordinate_precision="float32"):
    """Section that merges coincident vertices only within one mesh region.

    The cut is computed without point merging; vertices are then merged when
    they coincide *and* their polygons come from the same connected region
    (``REGION``), so nodal jumps across block contacts are preserved.
    """
    plane = vtk.vtkPlane()
    plane.SetOrigin(*_origin(axis, value))
    plane.SetNormal(*{"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis])
    cutter = vtk.vtkCutter()
    cutter.SetInputData(display_solid)
    if coordinate_precision == "float64":
        cutter.SetOutputPointsPrecision(vtk.vtkAlgorithm.DOUBLE_PRECISION)
    cutter.SetCutFunction(plane)
    cutter.SetLocator(vtk.vtkNonMergingPointLocator())
    cutter.Update()
    raw = pv.wrap(cutter.GetOutput())
    if raw.n_points <= min_points or raw.n_cells == 0:
        return None
    offsets, conn = polygons(raw)
    sizes = np.diff(offsets)
    region = np.asarray(raw.cell_data[REGION])
    b = np.asarray(display_solid.bounds, dtype=float)
    relative_quantum = 1e-13 if coordinate_precision == "float64" else 1e-7
    quantum = relative_quantum * float(np.linalg.norm(b[1::2] - b[0::2]) or 1.0)
    q = np.round(np.asarray(raw.points, dtype=np.float64)[conn] / quantum).astype(np.int64)
    owner = np.repeat(region, sizes)
    loc = np.unique(np.column_stack([owner, q]), axis=0, return_inverse=True)[1].ravel()
    # polygons that collapse to fewer than three distinct locations are dropped
    poly = np.repeat(np.arange(len(sizes)), sizes)
    distinct = np.unique(np.column_stack([poly, loc]), axis=0)[:, 0]
    keep = np.bincount(distinct, minlength=len(sizes)) >= 3
    used = keep[poly]
    _, first, new_ids = np.unique(loc[used], return_index=True, return_inverse=True)
    src_points = conn[used][first]
    kept_sizes = sizes[keep]
    faces = np.insert(new_ids.ravel(), np.r_[0, np.cumsum(kept_sizes)[:-1]], kept_sizes) if kept_sizes.size else np.zeros(0, int)
    out = pv.PolyData(np.asarray(raw.points)[src_points], faces=faces)
    for name in raw.point_data.keys():
        out.point_data[name] = np.asarray(raw.point_data[name])[src_points]
    for name in raw.cell_data.keys():
        if name != REGION:
            out.cell_data[name] = np.asarray(raw.cell_data[name])[keep]
    return out


def format_position(value) -> str:
    value = float(value)
    if value.is_integer():
        return str(int(value))
    return f"{value:.3f}".rstrip("0").rstrip(".")


# --------------------------------------------------------------------------- #
# Mesh-quality summary used by the build report and by ``sim2web check``
# --------------------------------------------------------------------------- #
def triangle_quality(mesh, relative_area: float = 1e-12) -> dict:
    """Count zero-/near-zero-area triangles after triangulation.

    A triangle is *degenerate* when its area is below
    ``relative_area * L**2``, where ``L`` is the diagonal of the product's
    bounding box.  Their total area and the source cells they belong to are
    reported so that their effect can be judged.
    """
    tri = mesh.triangulate()
    faces = tri.faces.reshape(-1, 4)[:, 1:] if tri.n_cells else np.zeros((0, 3), dtype=int)
    if faces.size == 0:
        return {"triangles": 0, "degenerate": 0}
    p = np.asarray(tri.points, dtype=np.float64)
    area = 0.5 * np.linalg.norm(np.cross(p[faces[:, 1]] - p[faces[:, 0]], p[faces[:, 2]] - p[faces[:, 0]]), axis=1)
    b = np.asarray(tri.bounds, dtype=float)
    diag = float(np.linalg.norm(b[1::2] - b[0::2]))
    limit = relative_area * diag * diag
    bad = area <= limit
    unique_faces = np.unique(np.sort(faces, axis=1), axis=0).shape[0]
    report = {"triangles": int(len(faces)), "degenerate": int(bad.sum()),
              "criterion": f"area <= {relative_area:g} * bbox_diagonal^2", "area_limit": limit,
              "degenerate_area_fraction": float(area[bad].sum() / area.sum()) if area.sum() > 0 else 0.0,
              "duplicate_triangles": int(len(faces) - unique_faces),
              "invalid_indices": int((faces < 0).sum() + (faces >= tri.n_points).sum())}
    if bad.any() and "Source_Cell_ID" in tri.cell_data:
        report["degenerate_source_cells"] = int(np.unique(np.asarray(tri.cell_data["Source_Cell_ID"])[bad]).size)
    return report
