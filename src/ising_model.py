# src/ising_model.py

import numpy as np

# Definimos las matrices de Pauli
pauli_x = np.array([[0, 1], [1, 0]])
pauli_y = np.array([[0, -1j], [1j, 0]])
pauli_z = np.array([[1, 0], [0, -1]])

def create_hamiltonian(n_spins: int, j_coupling: float, g_field: float) -> np.ndarray:
    """
    Construye la matriz del Hamiltoniano para el Modelo de Ising Transversal.

    Args:
        n_spins (int): El número de espines en el sistema.
        j_coupling (float): La fuerza de la interacción entre espines (J).
        g_field (float): La fuerza del campo magnético transversal (g).

    Returns:
        np.ndarray: La matriz del Hamiltoniano.
    """
    dimension = 2**n_spins
    
    # --- Construcción del término de interacción (-J * sum(Z_i * Z_{i+1})) ---
    interaction_term = np.zeros((dimension, dimension))
    for i in range(n_spins - 1):
        op_list = [np.identity(2) for _ in range(n_spins)] # CORRECCIÓN: Usamos np.identity
        op_list[i] = pauli_z
        op_list[i+1] = pauli_z
        
        operator = op_list[0]
        for op in op_list[1:]:
            operator = np.kron(operator, op)
        
        interaction_term += operator

    # --- Construcción del término de campo transversal (-g * sum(X_i)) ---
    field_term = np.zeros((dimension, dimension))
    for i in range(n_spins):
        op_list = [np.identity(2) for _ in range(n_spins)] # CORRECCIÓN: Usamos np.identity
        op_list[i] = pauli_x
        
        operator = op_list[0]
        for op in op_list[1:]:
            operator = np.kron(operator, op)
            
        field_term += operator

    hamiltonian = -j_coupling * interaction_term - g_field * field_term
    
    return hamiltonian

def find_ground_state_energy(hamiltonian: np.ndarray) -> float:
    """
    Calcula la energía del estado fundamental encontrando el eigenvalor más pequeño.

    Args:
        hamiltonian (np.ndarray): La matriz del Hamiltoniano.

    Returns:
        float: La energía del estado fundamental (el eigenvalor más pequeño).
    """
    eigenvalues = np.linalg.eigvalsh(hamiltonian)
    ground_state_energy = np.min(eigenvalues)
    return ground_state_energy

# --- Punto de entrada para ejecución directa (para pruebas) ---
if __name__ == '__main__':
    N_SPINS = 2
    J_COUPLING = 1.0
    G_FIELD = 1.0

    print(f"Calculando la solución clásica para {N_SPINS} espines.")
    print(f"Parámetros: J = {J_COUPLING}, g = {G_FIELD}")
    
    H = create_hamiltonian(n_spins=N_SPINS, j_coupling=J_COUPLING, g_field=G_FIELD)
    print("\nMatriz del Hamiltoniano (H):")
    print(H)

    exact_energy = find_ground_state_energy(H)
    print(f"\nEnergía exacta del estado fundamental (valor de referencia): {exact_energy:.6f}")