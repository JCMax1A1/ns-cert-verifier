"""Tests for verify_certificate.py.

Three layers:
  1. Structural: CheckResult and CHECKS are exposed.
  2. Positive: every check passes on the known-good dummy certificate
     and returns a non-empty evidence label.
  3. Substantive: every check rejects at least one mutation of the
     certificate -- it is not a rubber stamp.

Plus explicit assertions for the two checks the assignment named:
B3 tree condition ("field present") and B4 signs/weights
("asserted by input + inequalities verified by interval arithmetic").
"""

import copy
import importlib.util
import json
import pathlib
import subprocess
import sys

import pytest

HERE = pathlib.Path(__file__).parent

_spec = importlib.util.spec_from_file_location("v", HERE / "verify_certificate.py")
v = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v)


@pytest.fixture(scope="module")
def good_cert():
    maker = HERE / "make_dummy_certificate.py"
    if not maker.exists():
        pytest.skip("make_dummy_certificate.py missing")
    subprocess.run([sys.executable, str(maker)], cwd=HERE, check=True,
                   capture_output=True)
    return json.loads((HERE / "dummy_certificate.json").read_text())


def _all_paths(cert, prefix=()):
    if isinstance(cert, dict) and cert:
        for k, v_ in cert.items():
            yield from _all_paths(v_, prefix + (k,))
    elif isinstance(cert, list) and cert:
        for i, v_ in enumerate(cert):
            yield from _all_paths(v_, prefix + (i,))
    else:
        yield prefix


def mutations(cert):
    for path in _all_paths(cert):
        if not path:
            continue
        cur = cert
        for k in path:
            cur = cur[k]
        if isinstance(cur, (dict, list)) and not cur:
            continue
        if isinstance(cur, bool):
            newval = not cur
        elif isinstance(cur, (int, float)):
            newval = -1 if cur >= 0 else 1
        elif isinstance(cur, str):
            newval = ""
        elif isinstance(cur, list):
            newval = []
        elif isinstance(cur, dict):
            newval = {}
        else:
            continue
        if newval == cur:
            continue
        m = copy.deepcopy(cert)
        parent = m
        for k in path[:-1]:
            parent = parent[k]
        parent[path[-1]] = newval
        yield ".".join(map(str, path)), m


# ---- Layer 1: structural -------------------------------------------
def test_checkresult_exists():
    assert hasattr(v, "CheckResult")
    r = v.CheckResult(True, "x", "y")
    assert r.passed is True and r.evidence == "x" and r.detail == "y"
    assert bool(r) is True
    assert bool(v.CheckResult(False)) is False


def test_checks_registry_present():
    assert hasattr(v, "CHECKS") and len(v.CHECKS) >= 8
    for name, fn in v.CHECKS:
        assert isinstance(name, str) and name and callable(fn)


# ---- Layer 2: positive --------------------------------------------
@pytest.mark.parametrize("name,fn", v.CHECKS if hasattr(v, "CHECKS") else [])
def test_check_passes_on_dummy(good_cert, name, fn):
    r = fn(copy.deepcopy(good_cert))
    assert isinstance(r, v.CheckResult), f"{name} returned {type(r).__name__}"
    assert r.passed is True, f"{name} FAIL on dummy: {r.evidence} | {r.detail}"
    assert r.evidence, f"{name} returned empty evidence label"


# ---- Layer 3: substantive -----------------------------------------
@pytest.mark.parametrize("name,fn", v.CHECKS if hasattr(v, "CHECKS") else [])
def test_check_is_substantive(good_cert, name, fn):
    for _desc, mutated in mutations(good_cert):
        try:
            r = fn(mutated)
        except Exception:
            return  # rejected malformed input -> fails closed, fine
        if isinstance(r, v.CheckResult) and not r.passed:
            return
        if isinstance(r, bool) and not r:
            return
    pytest.fail(f"{name} passed every mutation -- not substantive")


# ---- Specific checks the assignment named -------------------------
def test_tree_missing_N_matrix_fails(good_cert):
    c = copy.deepcopy(good_cert)
    nodes = c["tree"]["nodes"]
    assert nodes, "dummy cert has no tree nodes"
    del nodes[0]["N_matrix"]
    r = v.b3_tree_condition(c)
    assert isinstance(r, v.CheckResult) and r.passed is False
    assert "N_matrix" in (r.detail or "")


def test_tree_evidence_label(good_cert):
    r = v.b3_tree_condition(copy.deepcopy(good_cert))
    assert r.passed is True
    assert "field present" in r.evidence


def test_signs_weights_V_false_fails(good_cert):
    c = copy.deepcopy(good_cert)
    c["V_invertible"] = False
    r = v.b4_signs_weights(c)
    assert isinstance(r, v.CheckResult) and r.passed is False


def test_signs_evidence_label(good_cert):
    r = v.b4_signs_weights(copy.deepcopy(good_cert))
    assert r.passed is True
    assert "asserted by input" in r.evidence
    assert "interval arithmetic" in r.evidence