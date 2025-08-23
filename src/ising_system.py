# src/ising_system.py

import pandas as pd
import random
import numpy as np

class IsingSystem:
    """
    Representa un sistema de espines del Modelo de Ising Transversal.
    
    Esta clase encapsula los parámetros del sistema y los métodos para
    resolverlo, como la diagonalización exacta.
    """
    def __init__(self, n_spins: int, j: float, g: float):
        """
        Inicializa el sistema de Ising.

        Args:
            n_spins (int): Número de espines (y qubits).
            j (float): Fuerza de acoplamiento de interacción.
            g (float): Fuerza del campo transversal.
        """
        self.n_spins = n_spins
        self.j = j
        self.g = g
        self.hamiltonian_matrix = None
        print(f"Sistema Ising de {n_spins} espines inicializado (J={j}, g={g}).")

    def _create_hamiltonian(self) -> np.ndarray:
        """
        Construye la matriz del Hamiltoniano. Es un método 'privado'.
        """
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
        Resuelve el sistema encontrando el eigenvalor más pequeño del Hamiltoniano.
        """
        eigenvalues = np.linalg.eigvalsh(self.hamiltonian_matrix)
        ground_state_energy = np.min(eigenvalues)
        return ground_state_energy 
    
    def solve_monte_carlo(self, steps: int, temperature: float) -> pd.DataFrame:
        """
        Simula el sistema usando el algoritmo de Metropolis (Monte Carlo).

        Args:
            steps (int): Número de pasos de Monte Carlo a realizar.
            temperature (float): La temperatura del sistema (T).

        Returns:
            pd.DataFrame: Un DataFrame de Pandas con la historia de la 
                          energía y magnetización en cada paso.
        """
        # 1. Estado inicial: espines aleatorios (-1 o 1)
        config = np.random.choice([-1, 1], size=self.n_spins)
        
        # Listas para guardar los resultados de cada paso
        history = []

        for step in range(steps):
            # 2. Elige un espín al azar para intentar voltearlo
            spin_to_flip = random.randint(0, self.n_spins - 1)
            
            # 3. Calcula el cambio de energía si se voltea el espín
            # (Simplificado para interacciones a primeros vecinos)
            delta_E = 2 * self.j * config[spin_to_flip] * (
                config[spin_to_flip - 1] + config[(spin_to_flip + 1) % self.n_spins]
            )

            # 4. Condición de Metropolis para aceptar el cambio
            if delta_E < 0 or random.random() < np.exp(-delta_E / temperature):
                config[spin_to_flip] *= -1  # Voltea el espín

            # 5. Guarda el estado actual
            magnetization = np.sum(config)
            history.append({'step': step, 'magnetization': magnetization})

        # 6. Convierte la historia en un DataFrame de Pandas
        return pd.DataFrame(history)