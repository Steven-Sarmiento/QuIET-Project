# execution_real_qpe.py

# --- LIBRERías ---
from src.ising_system import IsingSystem
import matplotlib.pyplot as plt
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler
from qiskit.visualization import plot_histogram
# --- CAMBIO #1: Importar la herramienta de transpilación ---
from qiskit import transpile


# --- INICIA SESIÓN EN IBM QUANTUM ---
try:
    service = QiskitRuntimeService(instance="QuIET-instance")
    print(f"Sesión iniciada en IBM Quantum en la instancia 'QuIET-instance'.")
except Exception as e:
    print(f"No se pudo iniciar sesión. Error: {e}")
    exit()


# --- PARÁMETROS ---
N_SPINS = 2
J_COUPLING = 1.0
G_FIELD = 1.0
QPE_QUBITS = 4
SHOTS = 8192


# --- OBTENER CIRCUITO ---
ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
_, qpe_circuit = ising_model.solve_qpe(num_evaluation_qubits=QPE_QUBITS)


# --- CONFIGURACIÓN Y EJECUCIÓN EN HARDWARE REAL ---
print("\nConfigurando la ejecución en hardware real...")
backend_real = service.backend('ibm_brisbane')
print(f"Backend seleccionado: {backend_real.name}")

sampler = Sampler(mode=backend_real)

# --- CAMBIO #2: Transpilar el circuito para el backend específico ---
print("Transpilando el circuito para que sea compatible con el hardware...")
isa_circuit = transpile(qpe_circuit, backend=backend_real)

print(f"Enviando trabajo con {SHOTS} shots a {backend_real.name}...")
# --- CAMBIO #3: Enviar el circuito ya transpilado ---
job = sampler.run(
    [isa_circuit],
    shots=SHOTS
)
print(f"Trabajo enviado exitosamente. ID del trabajo: {job.job_id()}")
print("Puedes monitorear el estado en la página de IBM Quantum.")

# --- ESPERAR Y MOSTRAR RESULTADOS ---
print("\nEsperando los resultados del trabajo... (esto puede tardar)")
result = job.result()
print("¡Trabajo completado!")

counts = result[0].data.meas.get_counts()

# Graficar el histograma del resultado
print("Generando histograma de resultados reales...")
plot_histogram(
    counts,
    number_to_keep=10,
    sort='value_desc',
    figsize=(15, 6),
    title=f"Resultados de {backend_real.name}"
)
plt.show()