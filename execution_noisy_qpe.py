# execution_noisy_qpe.py

# --- LIBRERÍAS ---
from src.ising_system import IsingSystem
import matplotlib.pyplot as plt
from qiskit_ibm_runtime import QiskitRuntimeService
from qiskit_aer.primitives import Sampler
from qiskit_aer.noise import NoiseModel
from qiskit.visualization import plot_histogram


# --- INICIA SESIÓN EN IBM QUANTUM ---
# Se conecta a tu cuenta de IBM Quantum usando la instancia que creaste.
try:
    service = QiskitRuntimeService(instance="QuIET-instance")
    print(f"Sesión iniciada en IBM Quantum en la instancia 'QuIET-instance'.")
except Exception as e:
    print(f"No se pudo iniciar sesión. Error: {e}")
    exit()


# --- PARÁMETROS DE LA SIMULACIÓN ---
N_SPINS = 2
J_COUPLING = 1.0
G_FIELD = 1.0
QPE_QUBITS = 4


# --- EJECUCIÓN DEL MODELO ---
# Se crea el modelo, se calcula la energía exacta (referencia) y el circuito cuántico.
ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
exact_energy = ising_model.solve_exact()
_, qpe_circuit = ising_model.solve_qpe(num_evaluation_qubits=QPE_QUBITS)


# --- CONFIGURACIÓN DE LA SIMULACIÓN RUIDOSA ---
print("\nConfigurando la simulación ruidosa...")
# Se elige un backend real para imitar su ruido.
backend_real = service.backend('ibm_brisbane')
print(f"Obteniendo modelo de ruido del backend: {backend_real.name}")

# Se construye el modelo de ruido a partir de la calibración del backend.
noise_model = NoiseModel.from_backend(backend_real)

# Se crea un Sampler local que usará el modelo de ruido.
sampler_ruidoso = Sampler(backend_options={'noise_model': noise_model})


# --- EJECUCIÓN DE LA SIMULACIÓN RUIDOSA ---
print("Ejecutando la simulación con el modelo de ruido...")
job_ruidoso = sampler_ruidoso.run([qpe_circuit], shots=8192).result()
distribucion_ruidosa = job_ruidoso.quasi_dists[0]


# --- RESULTADOS Y VISUALIZACIÓN ---
# Se grafica el histograma, pero mostrando solo los 10 resultados más probables
# para una mejor visualización.
print("Generando histograma de resultados...")
plot_histogram(
    distribucion_ruidosa.binary_probabilities(), 
    number_to_keep=10,       # Muestra solo las 10 barras más altas
    sort='value_desc',       # Ordena de mayor a menor probabilidad
    figsize=(15, 6)          # Hace la figura más ancha
)
plt.show()

# Se imprimen los resultados finales en la terminal.
print("\n--- COMPARACIÓN DE RESULTADOS ---")
print(f"Energía Exacta (Clásica): {exact_energy:.6f}")
print("El gráfico muestra la distribución de resultados de la simulación ruidosa.")