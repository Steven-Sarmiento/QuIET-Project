# compare_results.py

from src.ising_system import IsingSystem
import numpy as np

# --- PARÁMETROS DEL EXPERIMENTO (deben ser los mismos que usaste) ---
N_SPINS = 2
J_COUPLING = 1.0
G_FIELD = 1.0
QPE_QUBITS = 4

# --- RESULTADO DEL HARDWARE REAL ---
# Esta es la cadena de bits de la barra más alta de tu último gráfico.
# Tomamos los 4 bits de evaluación de energía ('0111') del resultado total '110111'.
most_probable_bitstring = '0111' 

# --------------------------------------------------------------------
# -------------------- INICIO DEL ANÁLISIS ---------------------------
# --------------------------------------------------------------------

# 1. OBTENER LA ENERGÍA TEÓRICA EXACTA
ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
exact_energy = ising_model.solve_exact()

# 2. CONVERTIR EL RESULTADO EXPERIMENTAL A ENERGÍA
# a. Convertir la cadena de bits a un número entero
decimal_value = int(most_probable_bitstring, 2)

# b. Convertir el entero a una fase (el resultado del QPE)
phase = decimal_value / (2**QPE_QUBITS)

# c. Convertir la fase en energía usando la relación directa E = -2 * fase
# El QPE nos da el valor absoluto de la energía, por lo que lo hacemos negativo
# para obtener la energía del estado fundamental (ground state).
experimental_energy = -2 * phase

# 3. COMPARAR LOS RESULTADOS Y CALCULAR EL ERROR
print("\n--- ANÁLISIS CUANTITATIVO DE RESULTADOS ---")
print(f"Energía Teórica (Exacta):      {exact_energy:.6f}")
print(f"Energía Experimental (Hardware): {experimental_energy:.6f}")
print("-" * 42)

# Calcular el error absoluto y porcentual
absolute_error = np.abs(exact_energy - experimental_energy)
percentage_error = (absolute_error / np.abs(exact_energy)) * 100

print(f"Error Absoluto:                {absolute_error:.6f}")
print(f"Error Porcentual:              {percentage_error:.2f}%")