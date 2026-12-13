# Configuration and input checklist

A case is described by one YAML (or JSON) file. Paths are relative to that
file. Unknown keys are rejected, so a misspelt option is reported instead of
being ignored. `sim2web inspect model.vtu --draft-config case.yaml` writes a
starting point; every line it marks `REVIEW` needs a decision by the analyst.

Any option can be overridden from the command line, for example
`sim2web build case.yaml --set sections.spacing=5 --set viewer.bands=12`.
Overrides are recorded in the configuration hash stored in `index.json`.

## Input checklist

Before configuring a new model, confirm the following. Sim2Web cannot infer
them from the file.

| Item | What to check | Configuration |
|---|---|---|
| File format | VTK XML unstructured grid (`.vtu`) with linear 3D cells (tetrahedra, hexahedra, wedges, pyramids) | `input.stages` |
| Displacement | a 3-component **PointData** array; its unit | `fields.displacement` |
| Stress | a 6-component array: **CellData** (zone/element stress, e.g. Itasca) or **PointData** (nodal stress, most FE codes); its **component order**; unit; sign convention | `fields.stress` |
| Categories | string or integer CellData (groups, materials, plastic state) to show as discrete classes | `fields.categories` |
| Voids | how excavated cells are represented: a label (e.g. `null`), zero stress, or a flag array | `geometry.excavation` |
| Discontinuities | whether neighbouring regions share nodes (continuum) or not (block/DEM models) | `geometry.exterior.internal_faces`, `sections.preserve_discontinuities` |
| Length unit | model coordinates in metres unless stated | `viewer.length_unit` (display only) |

**Stress-component order.** VTK files can name the components of an array
(`ComponentName0="XX" …`); Itasca's VTU export does. Use `order: from_file` to take
the order from these names (the default, and what `inspect --draft-config` writes
when they exist). An explicit order is checked against the file's names and the
build stops if they disagree; `sim2web validate` repeats this check
independently of the build. Accepted orders:

| `order` | Typical source |
|---|---|
| `from_file` | any file whose stress array carries `ComponentName` attributes |
| `XX,YY,ZZ,XY,XZ,YZ` | Itasca FLAC3D and 3DEC VTU exports (as declared in the example files) |
| `XX,YY,ZZ,XY,YZ,XZ` | Voigt order used by several FE codes |
| `XX,YY,ZZ,XY,YZ,ZX` | Voigt-type order (ZX is the same component as XZ) |

When names are missing, inspection writes an empty required order. The CLI
rejects that draft until the analyst declares the solver order, and the
workbench requires an explicit choice. Inspection does not assume a column
for vertical stress. A complete named set S11, S22, S33, S12, S13, S23 is
mapped to XX, YY, ZZ, XY, XZ, YZ in the order actually stored.

Declaring the wrong order changes the principal stresses, not the normal
components. Sim2Web v0.1 assumed `XY,YZ,XZ` for the FLAC3D cases although the
files declare `XY,XZ,YZ`; see `CHANGELOG.md` for the effect.

**Stress unit.** `inspect` and `build` compare the declared unit with the
vertical stress gradient: under gravity |σzz| grows by the unit weight
(5–30 kN/m³) per metre, so Pa, kPa and MPa differ by factors of 1,000 and the
order of magnitude decides. `build` warns when the declared unit is implausible
(`fields.stress.unit_check: false` disables the check, e.g. for models without
gravity).

The stage report records `stress_unit_check.assessment` and
`equivalent_unit_weight_kN_m3`. A plausible gravity-like fit whose inferred
unit matches the declaration is consistent. A fit supporting a different unit
emits an inconsistent warning. Insufficient occupied depth bins, an unsupported
gradient, a reversed slope or a poor linear fit (R² below 0.5) give an explicit
indeterminate result. A plausible gradient alone cannot establish the physical unit.

Units and signs are never changed. Principal stresses are sorted
algebraically: with the compression-negative convention of FLAC3D and 3DEC,
the most compressive principal stress is `Stress_Min_Principal`.

## Minimal example

```yaml
schema: sim2web-config/1
title: "Tunnel portal, stage 4"
input:
  stages:
    - {file: results/stage4.vtu, name: stage4}
fields:
  displacement: {name: Displacement, unit: m}
  stress: {name: Stress, order: from_file, unit: Pa, sign_convention: "tension positive"}
  categories:
    - {name: "Group Slot : Default", label: "Material", labels: {"1": "Granite", "2": "Fault gouge"}}
geometry:
  primary: excavation
  excavation: {enabled: true, strategy: labels_then_stress, null_threshold: 1.0e-6, contact_tolerance: 1.0e-3}
sections: {axes: [x, y, z], spacing: 10}
```

Several stages are given either as a list or as a glob:

```yaml
input:
  glob: results/stage_*.vtu     # natural order: stage_2 before stage_10
```

## Option reference

### `input`

| Key | Default | Meaning |
|---|---|---|
| `stages` | – | list of `{file, name, label}`; `name` defaults to the file stem |
| `glob` | – | alternative to `stages`; pattern relative to the configuration |
| `sort` | `natural` | ordering of globbed files: `natural` or `name` |

### `output`

| Key | Default | Meaning |
|---|---|---|
| `dir` | `site` | static package directory |
| `cache` | `model_cache` | sub-directory with `index.json` and the VTP products |
| `viewer` | `true` | copy the bundled viewer (`index.html`, `assets/`) into `dir` |

### `fields`

| Key | Meaning |
|---|---|
| `displacement.name`, `.unit` | source vector array; yields `TotalDisplacement`, `X_Disp`, `Y_Disp`, `Z_Disp` (PointData) |
| `stress.name`, `.order`, `.unit`, `.sign_convention` | source tensor array; yields `Stress_XX/YY/ZZ` and `Stress_Min/Mid/Max_Principal` (CellData); `order` defaults to `from_file` |
| `stress.check_file_order` | `true`: stop when an explicit `order` disagrees with the file's component names |
| `categories[]` | `{name, label, labels}`; yields integer codes `<name>_ID` (CellData) from the sorted unique values; `labels` maps raw values to legend text |
| `extra[]` | `{name, association: cell or point, label, unit}`; further scalar arrays published unchanged |

### `geometry`

| Key | Default | Meaning |
|---|---|---|
| `primary` | `exterior` | main browser object: `exterior` or `excavation` |
| `exterior.enabled` | `true` | extract the boundary of the retained solid |
| `exterior.split_by_group` | `true` | one surface per group, so internal group boundaries are kept |
| `exterior.internal_faces` | `auto` | faces with solid on both sides (block contacts, zones generated without merged gridpoints): `auto` drops them when the solid has more than one connected mesh region and otherwise leaves the surface unchanged; `keep`, `drop`, or write them as a separate `layer`. With `excavation.strategy: removed_zones` such faces are always removed from the excavation surface |
| `exterior.internal_faces_method` | `geometric` | `geometric`: a face is a contact when samples find an opposing boundary within the configured gap (finds conforming and non-conforming contacts); `coincident`: only faces that match another face vertex for vertex |
| `excavation.enabled` | `false` | extract the solid-side boundary of void cells |
| `excavation.strategy` | `labels_then_stress` | `labels`, `stress`, `labels_then_stress`, `field` or `removed_zones` |
| `excavation.null_threshold` | `1e-8` | `stress`: a cell is void when all six components are below this magnitude (native units) |
| `excavation.label_fields` | declared categories | `labels`: arrays searched for the tokens |
| `excavation.label_tokens` | `[null, excavated]` | case-insensitive substrings that mark void cells |
| `excavation.void_field` | – | `field`: CellData array, non-zero for void cells |
| `excavation.contact_tolerance` | `1e-3` | distance (model units) within which a solid-surface vertex counts as touching the void |
| `excavation.near_null_factor` | `100` | diagnostic: retained cells below `factor × threshold` are reported as at risk |
| `excavation.required` | `false` | fail if no void cell is found |
| `groups.field` | – | declared category that partitions the solid (exterior split, per-group averaging) |
| `groups.constant_fallback` | – | v0.1 compatibility only |
| `display_averaging` | `per_group` | cell-to-point averaging for `_DisplayOnly` copies: `per_group` or `whole_solid` |

### `sections`

| Key | Default | Meaning |
|---|---|---|
| `enabled` | `true` | generate sections |
| `axes` | `[x, y, z]` | section normals |
| `spacing` | `10` | distance between sections |
| `placement` | `integer_grid` | `integer_grid`: `int(min)`, `+spacing`, … `< max`; `interior`: `min+spacing`, … `< max`; `explicit`: only `positions` |
| `positions` | – | per-axis extra (or, with `explicit`, the only) positions |
| `min_points` | `10` | skip sections with this many points or fewer |
| `magnitude` | `vector_norm` | displacement magnitude on section vertices: norm of the interpolated vector, or `interpolated` nodal magnitudes (v0.1) |
| `preserve_discontinuities` | `false` | do not merge coincident vertices of different connected mesh regions (blocks) |

### `viewer`

| Key | Default | Meaning |
|---|---|---|
| `title`, `subtitle` | case title | page and panel heading |
| `default_field`, `default_axis` | first field / first axis | initial selection |
| `colormap` | `jet` | `jet`, `viridis`, `turbo`, `coolwarm`, `grayscale` |
| `bands` | `8` | number of colour bands for continuous fields |
| `range_mode` | `full` | `full` or `p5_p95` (values outside are clamped to the end colours, not changed) |
| `background` | white | RGB in 0–1 |

## Other solvers and formats

Sim2Web reads VTU. For other formats:

```bash
sim2web convert result.e result.vtu                       # Exodus: last time step
sim2web convert result.e result.vtu --time '#3'           # step index 3 (or --time first, --time 2.5)
pip install "sim2web[convert]"                            # meshio, for the formats below
sim2web convert result.med result.vtu --component-names S=XX,YY,ZZ,XY,YZ,XZ --rename U=Displacement
```

* **Exodus II** (MOOSE, Cubit, Sierra) is read with VTK's own reader and needs
  no extra package. Every time step is available (`--time`, default the last
  one), element blocks are combined into one mesh and kept as the category
  `ElementBlock`, and the mesh is **not** moved by the displacement field.
* **Other formats** go through meshio (MED from Code_Aster/Salome, XDMF from
  FEniCS, Gmsh, Nastran, legacy VTK); these files hold one state.
* Separate component arrays are assembled into one array whose component names
  come from the suffixes: `disp_x, disp_y, disp_z` become `disp` (X, Y, Z) and
  `stress_xx ... stress_xz` become `stress` (XX, YY, ZZ, XY, YZ, XZ in that
  order, whatever the order in the file). `--no-assemble` keeps them apart.
* 3D cells are kept, quadratic cells are reduced to their corner nodes, and
  `--component-names` stamps names on arrays that carry none (use the name
  before or after `--rename`).

Abaqus: `abaqus python tools/abaqus_odb_to_vtu.py job.odb job.vtu` writes nodal
`U` and stress `S` with component names from Abaqus' labels: at the element
centroid when the ODB can provide it, otherwise as nodal values (`NODAL`
output, or the average of `ELEMENT_NODAL` values). Without `--step` the last
step that has frames is used; an export that would contain no 3D continuum
element stops with exit code 2. Tested with mocks of the odbAccess API and the
R2019 crankshaft example ODB shipped with Abaqus 2020.

Nodal stress (PointData) is supported throughout: surfaces carry exact nodal
values, sections interpolate the six tensor components and compute principal
stresses from the interpolated tensor. Stress-based void criteria need cell
stress; use `labels`, `field` or `removed_zones` with nodal stress.

## Choosing the void (excavation) rule

0. **Deleted zones.** Some exports omit the excavated zones altogether (no
   void cells; the build report shows `void_cells: 0`). Use
   `strategy: removed_zones`: boundary faces of the solid that do not lie on a
   face of the model's bounding box are taken as the excavation surface. This
   assumes flat outer model boundaries; an irregular ground surface would be
   included as well.
1. **Labels first.** If the model carries an excavation label, use
   `strategy: labels`. It is exact and independent of the stress state.
2. **Zero stress.** FLAC3D null zones and 3DEC deleted zones export zero
   stress. Use `strategy: stress` with a threshold far below the smallest
   physical stress, then run `sim2web sensitivity case.yaml`: the boundary
   should not change over several decades of threshold. The build report lists
   a histogram of `log10(max|σ|)` for void and retained cells and the number of
   retained cells close to the threshold.
3. **Failure modes** of a stress rule: retained cells that genuinely carry
   near-zero stress (for example zones that failed in tension and were
   unloaded, or unloaded free blocks) are classified as void, which creates
   spurious cavities. Check `near_null_retained_cells` and the
   `label_agreement` block of `build_report.json`, and inspect the excavation
   layer in the viewer against the design geometry.
4. **Daylighting excavations.** Faces that share only a vertex with the void
   surface are included, so where an excavation reaches the model boundary a
   one-face rim of exterior faces belongs to the excavation layer.


## Contact gaps and field precision

`geometry.contact_gap_tolerance` is a positive absolute distance in model
length units. By default each stage uses one millionth of its original bounding
box diagonal. This scales with a change of coordinate units and decouples the
decision from face size, which can vary strongly on either side of a contact.
Use a smaller value for openings close to the acquisition resolution.
Exact shared vertex sets are identified first. The geometric method checks
the opposing boundary at multiple locations and confirms full overlap by
subtracting the projected opposing triangles within the gap slab. A partially
covered face with an exposed rim is retained. Area residuals below 1e-10 of
the tested triangle area are treated as arithmetic roundoff.
The upper distance limit is exclusive. The separate excavation
`contact_tolerance` selects solid/void boundary vertices or bounding planes.
The build report records the absolute contact gap and the chosen coverage mode.
With the geometric method, `geometry.contact_coverage: full` (default)
performs both the sample test and the projected-area check described above.
Use `geometry.contact_coverage: sampled` for faster processing of block or
fractured-rock meshes when small exposed rims are unimportant. It tests the
face centre and each centre-to-corner midpoint against another, oppositely
oriented boundary within the same exclusive gap limit, then skips projected
coverage. It can remove an entire partially exposed face if every sample
is covered. The sampled test is shared by both modes, so sampled mode can
only remove additional faces relative to full mode. Coverage does not affect
vertex-matched contacts or an exterior configured to keep internal faces.

The default relative error budget is `validation.relative_error_budget: 5.0e-5`.
To preserve intricate interfaces, set `sections.preserve_discontinuities: true`.
`sections.coordinate_precision: float64` retains higher precision cut coordinates
when a small coordinate change would substantially alter the interpolated field.
Quantitative field products remain Float32.

### Publication choices

Sim2Web selects faces without decimating the mesh. Direct quantitative
values are rounded once to Float32. The default field error limit is
5e-5 times the maximum absolute reference value. Derived fields and cuts
have independent references. Positions of published cuts are fixed at build
time. Rebuild to add an arbitrary plane.

For geometric contact removal, use `geometry.contact_coverage: full` by
default. It checks projected coverage after the gap and sample tests.
`sampled` skips that final check and suits rapid inspection of fractured
rock if missing small exposed patches is acceptable. Both treat sub-tolerance
gaps as potentially closed. T-junctions can remain. On the r16 workstation,
median processing fell from 924.43 to 118.95 s for C and 791.94 to 106.71 s
for F. Relative to full, sampled removed 180 and 149 more polygons. The
welded-reference audit found 178 and 147 partially exposed faces missing,
with exposed areas 10.662706 and 8.076443 m². Use full for boundary analysis.

The Abaqus ODB exporter defaults to `--quadratic subdivide`. Each C3D10,
C3D15 or C3D20 family element yields eight tetrahedra, wedges or bricks,
respectively. It retains midside nodal data. Face and body centres use
parent shape functions and carry `Interpolated_Node=1`. Centroidal stress
remains constant over siblings. `Source_Cell_ID` is the parent element
label within its instance. `VTU_Cell_ID` identifies the child in the VTU.
Use `--quadratic corner` for the previous linear geometry. Both are
approximations made before the publication error budget applies.

Use **Locate minimum** or **Locate maximum** for the active quantitative
field. Search all visible objects or select one. The search uses the
entire point or cell array even with the P5–P95 legend. The marker, camera
and probe identify the location, value and source cell. Section vertices
are interpolated and have no original node ID.

### Stress components in the tested exports

| Source | Order or variable names | Interpretation |
|---|---|---|
| FLAC3D A, B, D | XX YY ZZ XY XZ YZ | A and B check the declaration against VTU names. D reads names. |
| 3DEC C, F | XX YY ZZ XY XZ YZ | C checks the declaration. F reads names. |
| Abaqus G | S11 S22 S33 S12 S13 S23 | Map the actual ODB component labels to axes. |
| OpenGeoSys 6.5.9 E | XX YY ZZ XY YZ XZ | Declare the unnamed sigma array, checked by simple shear. |
| MOOSE H | stress_xx, stress_yy, stress_zz, stress_xy, stress_yz, stress_zx | Assemble named Exodus variables during conversion. |

Check the actual export. Solver names alone do not identify column order.
The gravity check is advisory and requires a gravity-dominated field.
Prefer explicit excavation groups. A stress-only rule cannot distinguish
a detached or unloaded zero-stress rock block from a null zone. A numeric
group code needs a verified interpretation.

### Network and browser scope

The Windows r17 trials used Chrome, Edge and Firefox for extrema checks.
In Chrome, A and C completed 24 cold starts and 240 new section loads
across unrestricted loopback, simulated 20/5 Mbit/s at 50 ms, request-level
30–70 ms delay and one injected first-section request reset. Index and
product reads retry transient failures up to twice, with visible status.
The six injected resets recovered. First-section medians were higher in
two of four comparisons with the preceding candidate. Three repetitions
cannot establish equivalent latency. Caddy on unrestricted loopback served
243 complete HTTP client downloads across 1, 10, 20 and 50 clients per
round. These tests do not establish behavior on a shared limited uplink,
during sustained outages or under packet loss. macOS remains untested.
