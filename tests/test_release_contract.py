"""Regression contracts for the v0.2.1 inspection, publication and validation paths."""
import numpy as np
import pyvista as pv
import pytest
import yaml

from sim2web.checks import stress_unit_check
from sim2web.config import ConfigError, config_from_dict
from sim2web.geometry import split_internal_faces
from sim2web.inspect import draft_config, inspect_vtu
from sim2web.pipeline import build
from sim2web.validate import budget_entry, probe_owner_edges, validate_package
from conftest import base_config, make_block_model


def test_draft_requires_declaration(tmp_path):
    mesh, _ = make_block_model(n=1, name_components=False)
    path = tmp_path / "unnamed.vtu"
    mesh.save(path)
    inspection = inspect_vtu(path)
    text = draft_config(inspection, path.name)
    assert "# REQUIRED: declare component order" in text
    assert inspection["stress_unit_check"]["status"] == "indeterminate"
    with pytest.raises(ConfigError, match="declare the order"):
        config_from_dict(yaml.safe_load(text), tmp_path)


@pytest.mark.parametrize("dtype", ["float32", "float64"])
def test_single_cell_publication(dtype, tmp_path):
    mesh, _ = make_block_model(n=1)
    mesh.point_data["Displacement"] = np.asarray(mesh.point_data["Displacement"], dtype=dtype)
    mesh.cell_data["Stress"] = np.asarray(mesh.cell_data["Stress"], dtype=dtype)
    for k, name in enumerate(("S11", "S22", "S33", "S12", "S23", "S13")):
        mesh.GetCellData().GetArray("Stress").SetComponentName(k, name)
    mesh.save(tmp_path/"one.vtu")
    cfg = config_from_dict(base_config("one.vtu", **{"fields.stress.order":"from_file",
                           "geometry.excavation.enabled":False, "sections.enabled":False}), tmp_path)
    logs = []
    result = build(cfg, log=logs.append)
    assert result.stages[0].report["contact_coverage"] == "full"
    assert any("indeterminate" in msg and "not enough" in msg for msg in logs)
    surface = pv.read(next(cfg.cache_dir.rglob("exterior_surface.vtp")))
    for attrs in [surface.GetPointData(), surface.GetCellData()]:
        for i in range(attrs.GetNumberOfArrays()):
            assert attrs.GetAbstractArray(i).GetNumberOfComponents() == 1
    full = validate_package(cfg)
    assert cfg.validation.relative_error_budget == 5e-5
    assert not full["failures"]
    groups = full["stages"]["s1"]["relative_error_budget"]["fields"]
    assert "Stress_Min_Principal" in groups["derived"]
    assert all("DisplayOnly" not in name for g in groups.values() for name in g)
    cfg.validation.relative_error_budget = 0
    assert any("exceeds budget" in msg for msg in validate_package(cfg)["failures"])


@pytest.mark.parametrize("gap,expected", [(0., 10), (.125 / 2, 10), (.125, 12), (.25, 12)])
@pytest.mark.parametrize("coverage", ["full", "sampled"])
def test_open_contact_threshold(gap, expected, coverage):
    def cube(x):
        m = pv.ImageData(dimensions=(2,2,2), origin=(x,0,0)).cast_to_unstructured_grid()
        m.points = m.points.astype("float64")
        return m
    solid = pv.merge([cube(0), cube(1 + gap)], merge_points=False)
    outer, _, _ = split_internal_faces(solid.extract_surface(), solid, gap_tolerance=.125, coverage=coverage)
    assert outer.n_cells == expected


def test_budget_denominator_and_zero():
    assert budget_entry(1., 1e8, 1e-5)["relative_error"] == 1e-8
    assert budget_entry(0., 0., 1e-5)["passed"]
    assert not budget_entry(1e-30, 0., 1e-5)["passed"]


def test_gravity_check_states():
    m = pv.ImageData(dimensions=(9,8,41)).cast_to_unstructured_grid()
    z = m.cell_centers().points[:,2]
    stress = np.zeros((len(z),6))
    stress[:,2] = (z-41.)*20.
    m.cell_data["S"] = stress
    assert stress_unit_check(m,"S",2,"kPa")["assessment"] == "consistent"
    assert stress_unit_check(m,"S",2,"Pa")["assessment"] == "inconsistent"
    m.cell_data["S"] = np.ones_like(stress)
    assert stress_unit_check(m,"S",2,"kPa")["assessment"] == "indeterminate"


def test_independent_probe_keeps_owner_at_coincident_edges():
    mesh = pv.ImageData(dimensions=(2, 2, 2)).cast_to_unstructured_grid()
    other = mesh.translate([1, 0, 0], inplace=False)
    mesh.point_data["value"] = np.ones(mesh.n_points)
    other.point_data["value"] = np.full(other.n_points, 7.)
    joined = pv.merge([mesh, other], merge_points=False)
    cells = np.array([0, 1])
    points = np.array([[1., 0., .375], [1., 0., .375]])
    field = np.asarray(joined.point_data["value"])
    probe, valid = probe_owner_edges(joined, cells, points, {"value": field}, 1e-8)
    assert valid.all()
    assert np.array_equal(np.sort(probe["value"]), [1., 7.])


def test_coincident_same_side_is_not_an_internal_contact():
    cube = pv.ImageData(dimensions=(2, 2, 2)).cast_to_unstructured_grid()
    solid = pv.merge([cube, cube], merge_points=False)
    outer, _, n = split_internal_faces(solid.extract_surface(), solid)
    assert n == 0 and outer.n_cells == 12


@pytest.mark.parametrize("coverage, expected_removed", [("full", 1), ("sampled", 2)])
def test_partial_contact_with_exposed_border(coverage, expected_removed):
    large = pv.ImageData(dimensions=(2, 2, 2)).cast_to_unstructured_grid()
    neighbour = pv.ImageData(dimensions=(2, 2, 2), origin=(1, .01, .01),
                             spacing=(1, .98, .98)).cast_to_unstructured_grid()
    solid = pv.merge([large, neighbour], merge_points=False)
    outer, _, removed = split_internal_faces(solid.extract_surface(), solid, coverage=coverage)
    # The small face is covered; the large one has a narrow exposed rim.
    assert removed == expected_removed and outer.n_cells == 12 - expected_removed


def test_thin_cell_cannot_fill_its_own_uncovered_rim():
    thin = pv.ImageData(dimensions=(2, 2, 2), spacing=(1e-4, 1, 1)).cast_to_unstructured_grid()
    adjacent = pv.ImageData(dimensions=(2, 2, 2), origin=(1e-4, .01, .01),
                            spacing=(1, .98, .98)).cast_to_unstructured_grid()
    solid = pv.merge([thin, adjacent], merge_points=False)
    outer, _, removed = split_internal_faces(solid.extract_surface(), solid, gap_tolerance=.001)
    assert removed == 1 and outer.n_cells == 11

def test_invalid_contact_coverage(tmp_path):
    with pytest.raises(ConfigError, match="geometry.contact_coverage"):
        config_from_dict(base_config("input.vtu", **{"geometry.contact_coverage": "approx"}), tmp_path)
