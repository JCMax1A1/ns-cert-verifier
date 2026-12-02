"""Direct non-point interval tests for Iv (issue #7 review)."""
import importlib.util
import pathlib

import pytest

HERE = pathlib.Path(__file__).parent
_spec = importlib.util.spec_from_file_location("v", HERE / "verify_certificate.py")
v = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(v)

try:
    from flint import arb
except ImportError:
    pytest.skip("python-flint not installed", allow_module_level=True)


def test_constructor_preserves_distinct_endpoints():
    a = v.Iv(arb(1), arb(2))
    assert not (a.lo == a.hi), f"constructor collapsed to [{a.lo},{a.hi}]"
    assert a.lo <= arb(1)
    assert a.hi >= arb(2)


def test_constructor_point_interval():
    a = v.Iv(arb(5))
    assert a.lo == a.hi


def test_addition_nonpoint():
    if not hasattr(v.Iv, "__add__"):
        pytest.skip("Iv has no __add__")
    a = v.Iv(arb(1), arb(2))
    b = v.Iv(arb(3), arb(4))
    c = a + b
    assert not (c.lo == c.hi), f"addition collapsed to [{c.lo},{c.hi}]"
    assert c.lo <= arb(4)
    assert c.hi >= arb(6)


def test_multiplication_nonpoint():
    if not hasattr(v.Iv, "__mul__"):
        pytest.skip("Iv has no __mul__")
    a = v.Iv(arb(2), arb(3))
    b = v.Iv(arb(4), arb(5))
    c = a * b
    assert not (c.lo == c.hi), f"multiplication collapsed to [{c.lo},{c.hi}]"
    assert c.lo <= arb(8)
    assert c.hi >= arb(15)


def test_sqrt_nonpoint():
    if not hasattr(v.Iv, "sqrt"):
        pytest.skip("Iv has no sqrt method")
    a = v.Iv(arb(4), arb(9))
    c = a.sqrt()
    assert not (c.lo == c.hi), f"sqrt collapsed to [{c.lo},{c.hi}]"
    assert c.lo <= arb(2)
    assert c.hi >= arb(3)