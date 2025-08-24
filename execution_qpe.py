# execution_qpe.py

# --- LIBRERÍAS ---
# Se importa la clase principal desde nuestro módulo 'src'
from src.ising_system import IsingSystem
# Se importa Matplotlib para poder mostrar el gráfico del circuito
import matplotlib.pyplot as plt

# --- BLOQUE DE PARÁMETROS ---
# Aquí se definen todas las constantes para la simulación.
# Esto hace que sea fácil modificar el experimento sin cambiar la lógica.
N_SPINS = 2         # Número de espines (y qubits) para el sistema.
J_COUPLING = 1.0    # Fuerza de la interacción entre espines.
G_FIELD = 1.0       # Fuerza del campo magnético transversal.
QPE_QUBITS = 4      # Precisión (en qubits) para el algoritmo QPE.

# --- BLOQUE DE EJECUCIÓN ---
# 1. Se crea una instancia de nuestra clase, pasándole los parámetros.
ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)

# 2. Se ejecutan los métodos de solución para obtener las energías y el circuito.
print("\n--- Solución con Estimación de Fase Cuántica (QPE) ---")
qpe_energy, qpe_circuit = ising_model.solve_qpe(num_evaluation_qubits=QPE_QUBITS)
exact_energy = ising_model.solve_exact()

# --- BLOQUE DE RESULTADOS ---
# Se imprimen los resultados numéricos en la terminal para una comparación directa.
print("\n--- COMPARACIÓN DE RESULTADOS ---")
print(f"Energía Exacta (Clásica):     {exact_energy:.6f}")
print(f"Energía Estimada (Cuántica):  {qpe_energy:.6f}")

# --- BLOQUE DE VISUALIZACIÓN ---
# Se muestra la ventana con el diagrama del circuito cuántico que se utilizó.
print("\nMostrando el circuito de QPE utilizado...")
qpe_circuit.draw('mpl')
plt.show()