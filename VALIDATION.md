# Validation — 23 December 2026

4/4 tests passed: sign and independent two-qubit unitary, Pauli channel and density positivity, quadratic ZNE, Wigner normalization/mean and negativity. Full six-node seeded run completed. No market data or quantitative CV-to-qubit mapping.

Python 3.12. Dependencies: numpy==2.3.5 scipy==1.17.0 matplotlib==3.10.8. Run `python -m unittest discover -s tests -v` (for src layout install editable first). The tests validate only the stated synthetic model and selected analytic limits.
