# Pratik Oli

Postbaccalaureate physics researcher at **St. Olaf College** · Reed College physics graduate (2026)

I study correlated quantum many-body systems with numerical and variational
quantum methods — exact diagonalization, Green's functions and spectral
properties of lattice models, and machine learning for ill-posed inverse
problems in physics.

![Charge conductivity σ(ω) of the eight-site t–J chain (t = 1, J = 0.4) at four temperatures, computed by exact diagonalization and the Kubo formula.](assets/kubo-conductivity-overlay.png)

*Finite-temperature charge conductivity of the t–J chain — from [KuboExact](https://github.com/pprraatttiikk/KuboExact).*

## Research

**Variational quantum algorithms for spectral functions.** Undergraduate
thesis *Where the Poles Lie* (Reed College, 2026; advisor: Darrell
Schroeter): subspace-search VQE (SSVQE) and VQE approaches to dynamical
response in the Hubbard and t–J models, benchmarked against exact
diagonalization.
[Thesis PDF](https://github.com/pprraatttiikk/where-the-poles-lie/blob/main/thesis.pdf) ·
[research code](https://github.com/pprraatttiikk/where-the-poles-lie/tree/main/research-code)

**Physics-informed machine learning for analytic continuation.** A PyTorch
pipeline that learns physical priors for continuing imaginary-time Green's
functions to real frequency in the one-dimensional Hubbard model, trained on
leakage-safe exact-diagonalization data with controlled noise.
[hubbard-analytic-continuation](https://github.com/pprraatttiikk/hubbard-analytic-continuation)

**Finite-temperature response of the t–J chain.** Exact diagonalization plus
the Kubo (Lehmann) formalism for the charge conductivity σ(ω) of the
eight-site t–J chain.
[KuboExact](https://github.com/pprraatttiikk/KuboExact)

## Selected repositories

| Repository | What it does | Stack |
| :-- | :-- | :-- |
| [where-the-poles-lie](https://github.com/pprraatttiikk/where-the-poles-lie) | Thesis: VQE/SSVQE for spectral functions in correlated lattice models | Python · PennyLane |
| [hubbard-analytic-continuation](https://github.com/pprraatttiikk/hubbard-analytic-continuation) | Learned priors for analytic continuation of Green's functions in the 1D Hubbard model | Python · PyTorch |
| [KuboExact](https://github.com/pprraatttiikk/KuboExact) | Exact diagonalization + Kubo formula for finite-temperature t–J conductivity | Python · NumPy/SciPy |

## Thesis

> Oli, P. S. (2026). *Where the Poles Lie: Variational Quantum Algorithms for
> Spectral Functions in Correlated Lattice Models*. Undergraduate thesis,
> Reed College.

[PDF](https://github.com/pprraatttiikk/where-the-poles-lie/blob/main/thesis.pdf) ·
[LaTeX source and research code](https://github.com/pprraatttiikk/where-the-poles-lie) ·
[CITATION.cff](https://github.com/pprraatttiikk/where-the-poles-lie/blob/main/CITATION.cff)

## Methods and tools

Exact diagonalization · Lehmann and Green's-function formalism · spectral
functions · Hubbard and t–J models · VQE/SSVQE · analytic continuation ·
Python · NumPy · SciPy · PyTorch · PennyLane · Matplotlib · LaTeX
