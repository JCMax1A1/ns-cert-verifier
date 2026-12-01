**Independent Arb/FLINT verifier ready — timeline for certificate release?**

Hi — I have built an independent Arb/FLINT verifier for the numerical certificate described in Appendix B of *Finite-time blow-up for the Navier–Stokes equations* (Alpöge–Buckmaster, 20 Nov 2026).

What it does:

- Reads a certificate file and checks it against the Appendix B conditions using **128-bit interval arithmetic** through `python-flint` (Arb/FLINT), matching the precision stated in the paper.
- Includes a **failure probe** — a deliberately corrupted certificate that the verifier must reject. The probe passes, so the verifier is substantive, not a rubber stamp.
- Maps every check to the corresponding Lean interface (`CellSystemCondition` → `IsExtendedCertificate` → `BreakdownOnSpace` / `BreakdownOnTorus`).

Repository: https://github.com/JCMax1A1/ns-cert-verifier

The certificate itself is not yet public; the README and the paper both state it will be released, and only the SHA-256 hash `3f7a335b…b22c5` is given. The verifier is ready to run the moment the certificate appears.

Two questions:

1. Is there a timeline for the certificate release?
2. Is the certificate format documented beyond Appendix B (JSON schema, field names, units)? If so, I will match the verifier to it exactly.

I am happy to share the verifier output against a test certificate, or to adjust field names if the intended format differs.