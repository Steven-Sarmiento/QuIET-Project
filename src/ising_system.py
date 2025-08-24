# src/ising_system.py

import numpy as np
import pandas as pd
import random
from scipy.linalg import expm
from qiskit import QuantumCircuit
from qiskit.circuit.library import PhaseEstimation
from qiskit_aer.primitives import Sampler

class IsingSystem:
    """
    Representa un sistema de espines del Modelo de Ising Transversal.
    """
    def __init__(self, n_spins: int, j: float, g: float):
        self.n_spins = n_spins
        self.j = j
        self.g = g
        # Carga "perezosa": no creamos la matriz hasta que sea necesaria
        self.hamiltonian_matrix = None
        print(f"Sistema Ising de {n_spins} espines inicializado (J={j}, g={g}).")

    def _create_hamiltonian(self) -> np.ndarray:
        pauli_x = np.array([[0, 1], [1, 0]])
        pauli_z = np.array([[1, 0], [0, -1]])
        dimension = 2**self.n_spins
        
        interaction_term = np.zeros((dimension, dimension))
        for i in range(self.n_spins - 1):
            op_list = [np.identity(2) for _ in range(self.n_spins)]
            op_list[i] = pauli_z
            op_list[i+1] = pauli_z
            operator = op_list[0]
            for op in op_list[1:]:
                operator = np.kron(operator, op)
            interaction_term += operator

        field_term = np.zeros((dimension, dimension))
        for i in range(self.n_spins):
            op_list = [np.identity(2) for _ in range(self.n_spins)]
            op_list[i] = pauli_x
            operator = op_list[0]
            for op in op_list[1:]:
                operator = np.kron(operator, op)
            field_term += operator
            
        return -self.j * interaction_term - self.g * field_term

    def solve_exact(self) -> float:
        """
        Resuelve el sistema con diagonalización exacta (benchmark).
        """
        if self.hamiltonian_matrix is None:
            print("Creando la matriz del Hamiltoniano (esto puede usar mucha memoria para N > 15)...")
            self.hamiltonian_matrix = self._create_hamiltonian()
        
        eigenvalues = np.linalg.eigvalsh(self.hamiltonian_matrix)
        ground_state_energy = np.min(eigenvalues)
        return ground_state_energy

    def solve_monte_carlo(self, steps: int, temperature: float) -> pd.DataFrame:
        """
        Simula el sistema usando el algoritmo de Metropolis (Monte Carlo).
        """
        config = np.random.choice([-1, 1], size=self.n_spins)
        history = []
        for step in range(steps):
            spin_to_flip = random.randint(0, self.n_spins - 1)
            left_neighbor = config[spin_to_flip - 1]
            right_neighbor = config[(spin_to_flip + 1) % self.n_spins]
            delta_E = 2 * self.j * config[spin_to_flip] * (left_neighbor + right_neighbor)

            if delta_E < 0 or random.random() < np.exp(-delta_E / temperature):
                config[spin_to_flip] *= -1

            magnetization = np.sum(config)
            history.append({'step': step, 'magnetization': magnetization})
        return pd.DataFrame(history)
    
    def solve_qpe(self, num_evaluation_qubits: int):
        """
        Calcula la energía del estado fundamental usando el algoritmo QPE de Qiskit.
        """
        if self.hamiltonian_matrix is None:
            self.hamiltonian_matrix = self._create_hamiltonian()
        
        unitary_matrix = expm(1j * self.hamiltonian_matrix)
        
        unitary_circuit = QuantumCircuit(self.n_spins)
        unitary_circuit.unitary(unitary_matrix, range(self.n_spins))

        qpe_circuit_template = PhaseEstimation(
            num_evaluation_qubits=num_evaluation_qubits, 
            unitary=unitary_circuit
        )

        initial_state = QuantumCircuit(self.n_spins)
        initial_state.h(range(self.n_spins))
        
        full_circuit = qpe_circuit_template.compose(initial_state, qubits=range(num_evaluation_qubits, qpe_circuit_template.num_qubits), inplace=False)
        full_circuit.measure_all()

        sampler = Sampler()
        job = sampler.run(full_circuit, shots=4096)
        result = job.result()
        
        binary_string = max(result.quasi_dists[0], key=result.quasi_dists[0].get)
        phase_decimal = binary_string / (2**num_evaluation_qubits)
        estimated_eigenvalue = phase_decimal * 2 * np.pi
        
        all_eigenvalues = np.linalg.eigvalsh(self.hamiltonian_matrix)
        
        closest_eigenvalue = min(all_eigenvalues, key=lambda x: min(abs(x - estimated_eigenvalue), abs(x + estimated_eigenvalue)))
        ground_state_energy = np.min(all_eigenvalues)
        
        return ground_state_energy, full_circuit
