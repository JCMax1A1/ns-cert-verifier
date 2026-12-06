"""Proof-critical input and adapter-contract regressions for RationalBall."""
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

import rational_interval
from rational_interval import RationalBall, arb, ctx
import verify_certificate as verifier
from verify_certificate import load_certificate_json


class RationalInputContractTests(unittest.TestCase):
    def setUp(self):
        ctx.prec = 128

    def test_boolean_values_are_rejected(self):
        for value in (True, False):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    arb(value)

    def test_binary_float_values_are_rejected(self):
        for value in (0.1, 1.0):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    arb(value)

    def test_decimal_values_are_exact_and_bounded(self):
        value = Decimal("1.0000000000000001")
        expected = Fraction(10000000000000001, 10000000000000000)
        self.assertEqual(arb(value), RationalBall(expected))
        with self.assertRaises(ValueError):
            arb(Decimal("1e5000"))

    def test_exact_point_and_disjointness_predicates_match_verifier_api(self):
        a = arb("0.78")
        b = arb("0.780")
        self.assertTrue(a.same_exact_point(b))
        self.assertTrue(a.provably_same_point(b))
        self.assertFalse(arb("0 +/- 1").provably_disjoint(0))
        self.assertTrue(arb("2 +/- 1/10").provably_disjoint(0))

    def test_b4_sign_check_runs_against_rational_backend(self):
        old_arb = verifier.arb
        had_ctx = hasattr(verifier, "ctx")
        old_ctx = getattr(verifier, "ctx", None)
        old_have_flint = verifier.HAVE_FLINT
        verifier.arb = rational_interval.arb
        verifier.ctx = rational_interval.ctx
        verifier.HAVE_FLINT = True
        try:
            cert = {
                "w": "0.78",
                "w_star": "0.780",
                "omega": "1",
                "M": "1",
                "d_j": ["1"],
                "V_invertible": True,
                "S_max": "1",
                "S": {"mode-a": "0.5"},
            }
            self.assertTrue(verifier.b4_signs_weights(cert).passed)
            cert["d_j"] = ["0 +/- 1"]
            self.assertFalse(verifier.b4_signs_weights(cert).passed)
        finally:
            verifier.arb = old_arb
            if had_ctx:
                verifier.ctx = old_ctx
            else:
                del verifier.ctx
            verifier.HAVE_FLINT = old_have_flint

    def test_json_decimal_tokens_are_preserved_exactly(self):
        token = "1.0000000000000001"
        expected = Fraction(10000000000000001, 10000000000000000)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "certificate.json"
            path.write_text('{"value":' + token + '}', encoding="utf-8")
            cert = load_certificate_json(path)
        self.assertIsInstance(cert["value"], Decimal)
        self.assertEqual(arb(cert["value"]), RationalBall(expected))

    def test_json_boolean_remains_boolean_and_is_not_numeric(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "certificate.json"
            path.write_text('{"value":true}', encoding="utf-8")
            cert = load_certificate_json(path)
        self.assertIs(cert["value"], True)
        with self.assertRaises(TypeError):
            arb(cert["value"])

    def test_json_duplicate_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "certificate.json"
            path.write_text('{"value":1,"value":2}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
                load_certificate_json(path)

    def test_json_nonfinite_constants_are_rejected(self):
        for token in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(token=token), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "certificate.json"
                path.write_text('{"value":' + token + '}', encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "non-standard JSON constant"):
                    load_certificate_json(path)

    def test_json_root_must_be_an_object(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "certificate.json"
            path.write_text('[1, 2, 3]', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "root must be a JSON object"):
                load_certificate_json(path)


if __name__ == "__main__":
    unittest.main()
