# Methodology

## Hamiltonian of the Transverse Ising Model

For a system of $N$ spins, the Transverse Ising Model Hamiltonian is defined as:

$$
H = -J \sum_{i=0}^{N-2} \sigma_z^{(i)} \sigma_z^{(i+1)} 
    - g \sum_{i=0}^{N-1} \sigma_x^{(i)}
$$

where $J$ is the coupling constant, $g$ is the transverse field strength, and $\sigma_{x,z}^{(i)}$ are the Pauli matrices. This model has been widely studied in the context of quantum phase transitions\cite{Sachdev2011} and in its original formulation\cite{Pfeuty1970}.

In this study, we used $N=2$, $J=0.9$, and $g=1.3$.

---

## Quantum Phase Estimation (QPE) Algorithm

The QPE algorithm estimates the phase $\phi$ of an eigenvalue $e^{i2\pi\phi}$ of a unitary operator $U = e^{-iHt}$\cite{NielsenChuang2000,Kitaev1995}. The phase $\phi$ is related to the energy $E$ of the system as:

$$
E = -\frac{2\pi\phi}{t}
$$

with evolution time $t = 1.0$.

We used 4 evaluation qubits, which sets the resolution of the algorithm to $1/16$. This choice balances experimental feasibility on NISQ hardware with precision, at the cost of introducing a **quantization error**\cite{Lin2022,Itoko2024,QPEAlgorithmWiki}.

---

## Experimental Setup

The quantum circuit for QPE consists of two registers: the **evaluation register** (top) and the **system register** (bottom). Controlled-$U^{2^k}$ gates implement successive powers of the time evolution operator $U = e^{-iHt}$. Finally, the inverse quantum Fourier transform (IQFT) converts phase information into the evaluation register for measurement.

Experiments were performed using the **Qiskit** framework with three configurations:

1. **Ideal Simulation:** Using `qiskit_aer.primitives.Sampler`.
2. **Noisy Simulation:** With the calibrated noise model of the backend `ibm_brisbane`, including decoherence and gate errors.
3. **Real Hardware:** Execution on `ibm_brisbane`.

All experiments were run with 8192 shots. The reported percentage error is the absolute relative error:

$$
\text{Error (\%)} = \frac{|E_{\text{est}} - E_0|}{|E_0|} \times 100
$$

---

## Data Analysis

The measured bitstrings were converted to energy estimates using the QPE formula. Histograms of probability distributions were generated for each experiment to visualize the most likely outcomes. Particular attention was paid to the highest probability bitstrings, the appearance of the correct ground state energy, and the effect of noise on distribution spread.

---

## References

* \citet{NielsenChuang2000} Nielsen, M. A., & Chuang, I. L. (2000). *Quantum Computation and Quantum Information*. Cambridge University Press.
* \citet{Kitaev1995} Kitaev, A. (1995). *Quantum measurements and the Abelian Stabilizer Problem*.
* \citet{Lin2022} Lin, C., et al. (2022). *QPE with limited qubits*.
* \citet{Itoko2024} Itoko, T., et al. (2024). *Noise modeling in Qiskit simulations*.
* \citet{Pfeuty1970} Pfeuty, P. (1970). *The one-dimensional Ising model with a transverse field*.
* \citet{Sachdev2011} Sachdev, S. (2011). *Quantum Phase Transitions*. Cambridge University Press.
* \citet{AspuruGuzik2005} Aspuru-Guzik, A., et al. (2005). *Simulating chemistry on a quantum computer*.
* \citet{QPEAlgorithmWiki} QPEAlgorithmWiki. (n.d.). *Quantum Phase Estimation algorithm*.

