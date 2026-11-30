# ns-cert-verifier

Independent Arb/FLINT verifier for the numerical certificate required by
Appendix B of Alpoge-Buckmaster, *Finite-time blow-up for the Navier-Stokes
equations* (20 November 2026).

The paper publishes only the SHA-256 hash of the certificate:

    3f7a335b84b6c7631742cacc5343dfcd11cf72f5221ff79b2b9268790b4b22c5

This verifier is ready the moment the certificate is released. It checks the
published hash, validates the structural schema, and runs eight Appendix B
group checks (B.1-B.4) at 128-bit interval precision via `python-flint`.
A controlled failure probe demonstrates that each check isolates the specific
field it depends on.

## Quick start

    pip install python-flint
    python make_dummy_certificate.py
    python verify_certificate.py dummy_certificate.json --full --skip-hash
    python failure_probe.py dummy_certificate.json
    python verify_certificate.py corrupted.json --full --skip-hash

## When the real certificate is released

    python verify_certificate.py certificate.json --full

No `--skip-hash` this time. The verifier checks the published hash against the
real data and returns a definitive PASS or FAIL for each of the eight groups.

## Manuscript

`ns_cert_verifier.tex` is the accompanying module paper, including an AI
Disclosure Statement in accordance with Taylor & Francis policy.

## License

MIT
