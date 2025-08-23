# execute_qpe.py

from src.ising_system import IsingSystem

# --- PARÁMETROS ---
# QPE solo es viable para sistemas pequeños. Volvemos a 2 espines.
N_SPINS = 2
J_COUPLING = 1.0
G_FIELD = 1.0
# Número de qubits de evaluación para QPE. A más qubits, más precisión.
QPE_QUBITS = 8 

# --- EJECUCIÓN ---
# 1. Creamos la instancia del sistema
ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)

# 2. Resolvemos con QPE
print("\n--- Solución con Estimación de Fase Cuántica (QPE) ---")
qpe_energy = ising_model.solve_qpe(num_evaluation_qubits=QPE_QUBITS)

# 3. Resolvemos con el método clásico para comparar
exact_energy = ising_model.solve_exact()

# 4. Mostramos ambos resultados
print("\n--- COMPARACIÓN DE RESULTADOS ---")
print(f"Energía Exacta (Clásica):     {exact_energy:.6f}")
print(f"Energía Estimada (Cuántica):  {qpe_energy:.6f}")