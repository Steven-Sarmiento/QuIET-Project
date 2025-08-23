# execute_qpe.py

from src.ising_system import IsingSystem
import matplotlib.pyplot as plt

# --- PARÁMETROS ---
N_SPINS = 2
J_COUPLING = 1.0
G_FIELD = 1.0
QPE_QUBITS = 4

# --- EJECUCIÓN ---
ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)

print("\n--- Solución con Estimación de Fase Cuántica (QPE) ---")
qpe_energy, qpe_circuit = ising_model.solve_qpe(num_evaluation_qubits=QPE_QUBITS)

exact_energy = ising_model.solve_exact()

# --- COMPARACIÓN DE RESULTADOS ---
print("\n--- COMPARACIÓN DE RESULTADOS ---")
print(f"Energía Exacta (Clásica):     {exact_energy:.6f}")
print(f"Energía Estimada (Cuántica):  {qpe_energy:.6f}")

# --- VISUALIZACIÓN DEL CIRCUITO ---
print("\nMostrando el circuito de QPE utilizado...")
qpe_circuit.draw('mpl')
plt.show()