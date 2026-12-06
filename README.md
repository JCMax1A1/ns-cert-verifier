# ns-cert-verifier

Independent Arb/FLINT verifier work for the numerical certificate described in
Appendix B of Alpöge–Buckmaster, *Finite-time blow-up for the Navier–Stokes
equations* (20 November 2026).

The paper publishes this SHA-256 certificate hash:

    3f7a335b84b6c7631742cacc5343dfcd11cf72f5221ff79b2b9268790b4b22c5

## Important scope warning

**This is a partial verifier, not a complete proof-certificate verifier.** The
current implementation has eight check groups, but some are structural or
presence-only checks and some conditions are still supplied as assertions by
the input. A PASS means only that the implemented checks passed. It does not
certify every Appendix B hypothesis, establish the profile-to-solution
argument, or prove the Navier–Stokes theorem.

See VERIFIER_SCOPE.md for the current check-by-check coverage and outstanding
obligations. The actual certificate bytes and a complete manifest are not
included in this repository.

## Interval arithmetic contract

Iv uses outward-rounded Arb endpoints. It does not convert proof-critical
values to Python floats. `same_exact_point()` and `provably_disjoint()` expose
explicit proof predicates. `==` and `!=` compare represented enclosures with
ordinary equality/complement semantics; they do not prove equality or
separation of the underlying real values. For overlapping enclosures, both
explicit proof predicates are false. Multiplication encloses all four endpoint
products using Arb union, rather than Python min/max on possibly overlapping
balls. Binary-float and boolean inputs are rejected.

The standard-library regression test test_iv_semantics_stdlib.py uses an exact
Fraction interval model to test the wrapper contract without optional
dependencies. It is not a replacement for running the python-flint
integration tests.

## Quick start

Install the pinned arithmetic dependency and test runner in an isolated
environment, then run:

    python make_dummy_certificate.py
    python verify_certificate.py dummy_certificate.json --full --skip-hash
    python failure_probe.py dummy_certificate.json
    python verify_certificate.py corrupted.json --full --skip-hash
    pytest -q

The dummy certificate tests code paths only. It is not the paper's certificate
and provides no evidence for the claimed blow-up construction.

## When the real certificate is released

Before any definitive certificate assessment:

1. Obtain the exact certificate bytes and complete file manifest.
2. Verify the published hash and serialization convention.
3. Complete the missing mathematical checks listed in VERIFIER_SCOPE.md.
4. Pin python-flint/FLINT versions and reproduce all outward-rounded checks.
5. Independently reconcile the verifier checks with the paper and Lean
   hypotheses.

A successful run of the current partial checker must not be described as
verification of the theorem.

## Manuscript

ns_cert_verifier.tex is the accompanying module paper.

## License

MIT


## Interval soundness contract

The verifier's `Iv` type represents a closed interval with outward-rounded Arb endpoints. Decimal and rational string inputs retain exact `Fraction` metadata where possible; binary floating-point inputs are rejected rather than silently treated as exact data.

- `Iv.__eq__` compares the represented interval enclosures and is reflexive. Distinct enclosures are not equal merely because their floating-point midpoints coincide.
- `Iv.same_exact_point(other)` returns true only when both intervals are proved to be the same exact point; use this for mathematical equality obligations such as `w = w_star`.
- `Iv.__ne__` follows Python's complement-of-equality semantics. It is **not** a proof that two interval enclosures are disjoint.
- Use `Iv.provably_disjoint(other)` when a proof of separation is required, including checks that a denominator or coefficient is nonzero.
- Multiplication encloses all four endpoint products with Arb's outward-rounded hull operation; it never orders overlapping Arb balls with Python `min()` or `max()`.
- Exact rational metadata is propagated through addition and multiplication when both operands have exact rational bounds.

These safeguards address interval arithmetic semantics only. They do not substitute for the missing full numerical certificate or establish that the paper's complete certificate has been independently reproduced.

## Standard-library rational backend and JSON contract

`rational_interval.py` provides an independent exact-rational interval backend for the operations currently used by the partial verifier. It implements the same proof-predicate interface needed by B4: `same_exact_point()`, `provably_same_point()`, and `provably_disjoint()`. Its multiplication and hull operations use exact `Fraction` arithmetic.

Proof-critical scalar inputs accept integers, `Fraction`, `Decimal`, and bounded decimal/rational strings. Booleans and binary floats are rejected. The certificate loader parses JSON decimal tokens directly as `Decimal`, rejects duplicate object keys and non-standard `NaN`/`Infinity` constants, and requires a JSON object at the root. This prevents a decimal token such as `1.0000000000000001` from being rounded to binary64 `1.0` before verification.

Run the standard-library-only contract tests with:

    python3 -B -m unittest -v test_rational_interval test_rational_interval_contract test_iv_semantics_stdlib

The rational backend is an independent arithmetic implementation, not a complete certificate verifier. It does not replace the pinned python-flint/FLINT integration run, missing certificate payload, or field-by-field proof-obligation audit.
