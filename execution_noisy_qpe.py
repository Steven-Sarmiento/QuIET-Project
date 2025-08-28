# =================================================================
# execution_noisy_qpe.py (Versión Optimizada)
# Simulación de QPE con un modelo de ruido realista de un
# backend de IBM Quantum para predecir el rendimiento en hardware.
# =================================================================

# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem
import matplotlib.pyplot as plt
from qiskit_ibm_runtime import QiskitRuntimeService
# Usamos AerSimulator para poder inyectar un modelo de ruido localmente.
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
from qiskit.visualization import plot_histogram
from qiskit import transpile
import numpy as np

# --- 2. FUNCIÓN DE ANÁLISIS (Reutilizada) ---
def analyze_qpe_results(counts, exact_energy, qpe_qubits, t_evolution):
    """
    Analiza los resultados de una simulación QPE y muestra un reporte detallado.

    Args:
        counts (dict): Diccionario de conteos {bitstring: num_shots}.
        exact_energy (float): Valor exacto de la energía para comparación.
        qpe_qubits (int): Número de qubits de evaluación usados.
        t_evolution (float): Tiempo de evolución 't' usado en el circuito.
    """
    # Se encuentra el bitstring con el conteo más alto.
    bitstring_max = max(counts, key=counts.get)
    total_shots = sum(counts.values())
    prob_max = counts[bitstring_max] / total_shots

    # --- Conversión del bitstring a energía ---
    phase_decimal = int(bitstring_max, 2)
    phi_raw = phase_decimal / (2 ** qpe_qubits)
    phi_corrected = ((phi_raw + 0.5) % 1) - 0.5
    estimated_energy = (2 * np.pi * phi_corrected) / t_evolution
    
    # --- Cálculo de errores ---
    error_absoluto = abs(estimated_energy - exact_energy)
    error_porcentual = (error_absoluto / abs(exact_energy)) * 100 if exact_energy != 0 else 0

    # --- Impresión del reporte ---
    print("\n" + "="*60)
    print("       RESULTADOS DE LA SIMULACIÓN CON RUIDO")
    print("="*60)
    print(f"🔹 Energía Exacta (Clásica):         {exact_energy:10.6f}")
    print(f"🔹 Energía Estimada (QPE Ruidosa):   {estimated_energy:10.6f}")
    print(f"🔹 Error Porcentual:                 {error_porcentual:9.2f}%")
    print("="*60)
    print(f"\n📈 Resultado Cuántico Detallado:")
    print(f"   Bitstring más probable: '{bitstring_max}' (con probabilidad {prob_max:.3f})")
    print(f"   Fase corregida:         {phi_corrected:.4f} (a partir de fase cruda {phi_raw:.4f})")
    print(f"   Error absoluto:         {error_absoluto:.6f}")

# --- 3. SCRIPT PRINCIPAL ---
def main():
    """Flujo de ejecución principal del script."""
    # --- PARÁMETROS ---
    N_SPINS = 2
    J_COUPLING = 1.0
    G_FIELD = 1.0
    QPE_QUBITS = 4
    SHOTS = 8192

    # --- PASO 1: INICIALIZACIÓN DEL SISTEMA Y CIRCUITO ---
    print("--- PASO 1: CONSTRUYENDO MODELO Y CIRCUITO ---")
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    exact_energy = ising_model.solve_exact()
    qpe_circuit = ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
    print(f"   Energía exacta calculada: {exact_energy:.6f}")

    # --- PASO 2: CONFIGURACIÓN DEL SIMULADOR RUIDOSO ---
    print("\n--- PASO 2: CONFIGURANDO SIMULADOR CON RUIDO ---")
    try:
        service = QiskitRuntimeService(instance="QuIET-instance")
        backend_real = service.backend('ibm_brisbane')
        print(f"   ✅ Sesión iniciada. Usando modelo de ruido de: {backend_real.name}")
        noise_model = NoiseModel.from_backend(backend_real)
        # Se crea un simulador que imita al hardware real.
        sim_noisy = AerSimulator(noise_model=noise_model)
    except Exception as e:
        print(f"   ❌ No se pudo iniciar sesión o cargar el backend. Error: {e}")
        print("    Continuando sin modelo de ruido.")
        sim_noisy = AerSimulator() # Se usa un simulador ideal como fallback.

    # --- PASO 3: TRANSPILACIÓN Y EJECUCIÓN ---
    print("\n--- PASO 3: TRANSPILANDO Y EJECUTANDO SIMULACIÓN ---")
    # Es crucial transpilar el circuito para que se descomponga en las
    # compuertas básicas que el modelo de ruido entiende.
    qpe_circuit_transpiled = transpile(qpe_circuit, sim_noisy)
    print("   Circuito transpilado. Ejecutando simulación ruidosa...")
    
    result = sim_noisy.run(qpe_circuit_transpiled, shots=SHOTS).result()
    counts = result.get_counts()
    print(f"✅ Simulación completada con {SHOTS} shots.")

    # --- PASO 4: ANÁLISIS DE RESULTADOS ---
    print("\n--- PASO 4: ANÁLISIS DE RESULTADOS ---")
    analyze_qpe_results(
        counts=counts,
        exact_energy=exact_energy,
        qpe_qubits=QPE_QUBITS,
        t_evolution=ising_model.t_evolution
    )

    # --- PASO 5: VISUALIZACIÓN ---
    print("\n--- PASO 5: GENERANDO HISTOGRAMA ---")
    plot_histogram(
        counts,
        number_to_keep=10,
        sort='value_desc',
        title=f"Resultados de Simulación con Ruido de '{backend_real.name}'"
    )
    print("✅ Gráfico listo. Mostrando ventana...")
    plt.show()

# --- PUNTO DE ENTRADA DEL SCRIPT ---
if __name__ == '__main__':
    main()