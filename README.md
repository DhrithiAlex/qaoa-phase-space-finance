# Phase-space illustrations and noisy QAOA Max-Cut

![Numerical result from the default laboratory configuration](assets/cover.png)

## Interactive numerical laboratory

**Noisy weighted Max-Cut laboratory** — a local computational application with parameter controls, calculated metrics, numerical plots and JSON export. Results are derived from the documented model and are not experimental observations.

~~~bash
python -m pip install numpy
python lab.py
~~~

Open http://127.0.0.1:8000. Run the independent reference tests with `python -m unittest discover -s tests -p test_lab.py -v`. Read [the derivation, benchmarks and model limitations](docs/MATHEMATICS.md). The server binds to loopback only.

## Original project and validation record

A six-node **synthetic weighted graph** inspired by financial routing terminology. Its weights are illustrative, not verified market data. Partitioning this graph is not a validated execution or investment strategy. The objective is weighted Max-Cut, C=Σ w(1−ZiZj)/2, and the minimized energy is −C. The phase circuit uses the nonconstant Hamiltonian +Σw ZiZj/2. All costs and sampled cuts follow the same convention.

The p=1 simulator computes exact NumPy density matrices with stipulated local stochastic Pauli depolarization after each drive or cost gate (probability p of X/Y/Z error, each p/3). A three-point quadratic extrapolation in the stipulated error-rate scale is evaluated separately from raw noisy readout. Its extrapolated objective may not be a physical expectation; finite sample outcomes are generated from the raw state, not the extrapolation. Optimizer success flags and exhaustive optimum are reported. No advantage, hardware performance, or investment return is claimed.

The separate Wigner illustration uses Gaussian displacement smoothing, not amplitude loss or a calibrated model of qubit depolarization. Coherent and squeezed Gaussian Wigner functions can both be nonnegative; Wigner negativity is not equivalent to nonclassicality or any field-mean condition. Peak-height change is reported separately from negativity. The scale choices are independently stipulated, not inferred from Wigner peak loss. Earlier outputs and claims of isomorphism, real-world routing, or quantitative Wigner-based calibration are superseded.

Install `python -m pip install -r requirements.txt`; run `python simulation.py` and `python -m unittest discover -s tests -v`. The updated run writes results_verified.json. No PennyLane dependency is required for this exact small-system core; the optional graph helper requires networkx.
