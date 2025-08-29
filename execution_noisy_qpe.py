# =================================================================
# execution_noisy_qpe.py (Versión Definitiva y Comentada)
#
# Simulación de Estimación de Fase Cuántica (QPE) en el Modelo de Ising
# bajo un modelo de ruido realista extraído de hardware IBM Quantum.
#
# Flujo general:
# 1. Construir el sistema físico (Modelo de Ising).
# 2. Cargar el modelo de ruido calibrado desde un backend real.
# 3. Transpilar el circuito según la arquitectura del backend.
# 4. Ejecutar la simulación con ruido.
# 5. Analizar y guardar los resultados.
# =================================================================

# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem               # Definición del Hamiltoniano y construcción del circuito QPE
import matplotlib.pyplot as plt                        # Para visualización adicional
from qiskit_ibm_runtime import QiskitRuntimeService    # Acceso a backends de IBM Quantum
from qiskit_aer import AerSimulator                    # Simulador de Qiskit AER
from qiskit_aer.noise import NoiseModel                # Modelado de ruido a partir del backend
from qiskit.visualization import plot_histogram        # Histograma de resultados de medición
from qiskit import transpile                           # Transpilación de circuitos para hardware específico
import numpy as np
import os                                              # Manejo de rutas y carpetas

# --- 2. FUNCIÓN DE ANÁLISIS ---
def analyze_qpe_results(counts, exact_energy, qpe_qubits, t_evolution):
    """
    Analiza los resultados de la simulación ruidosa y muestra un reporte.

    Args:
        counts (dict): Conteos de mediciones {bitstring: ocurrencias}.
        exact_energy (float): Energía exacta de referencia (solución clásica).
        qpe_qubits (int): Número de qubits de evaluación usados en QPE.
        t_evolution (float): Tiempo de evolución del Hamiltoniano.
    """

    # --- Procesamiento de resultados ---
    bitstring_max = max(counts, key=counts.get)     # Bitstring más frecuente
    total_shots = sum(counts.values())              # Total de mediciones
    prob_max = counts[bitstring_max] / total_shots  # Probabilidad asociada

    # --- Conversión del bitstring a energía ---
    phase_decimal = int(bitstring_max, 2)                  # Binario → decimal
    phi_raw = phase_decimal / (2 ** qpe_qubits)            # Fase cruda normalizada
    phi_corrected = ((phi_raw + 0.5) % 1) - 0.5            # Ajuste a rango [-0.5, 0.5)
    estimated_energy = (2 * np.pi * phi_corrected) / t_evolution

    # --- Errores de estimación ---
    error_absoluto = abs(estimated_energy - exact_energy)
    error_porcentual = (error_absoluto / abs(exact_energy)) * 100 if abs(exact_energy) > 1e-12 else 0

    # --- Reporte en consola ---
    print("\n" + "="*60)
    print("       RESULTADOS DE LA SIMULACIÓN CON RUIDO")
    print("="*60)
    print(f"🔹 Energía Exacta (Clásica):         {exact_energy:12.8f}")
    print(f"🔹 Energía Estimada (QPE Ruidosa):   {estimated_energy:12.8f}")
    print(f"🔹 Error Porcentual:                 {error_porcentual:11.4f}%")
    print("="*60)

    # Detalle adicional
    print(f"\n📈 Resultado Cuántico Detallado:")
    print(f"   Bitstring más probable: '{bitstring_max}' (p={prob_max:.4f})")
    print(f"   Fase corregida:         {phi_corrected:.6f} (fase cruda {phi_raw:.6f})")
    print(f"   Error absoluto:         {error_absoluto:.8f}")

# --- 3. SCRIPT PRINCIPAL ---
def main():
    """Ejecución principal del flujo QPE con modelo de ruido realista."""

    # --- Parámetros físicos y de simulación ---
    N_SPINS = 2
    J_COUPLING = 0.9
    G_FIELD = 1.3
    QPE_QUBITS = 4
    SHOTS = 8192
    BACKEND_TARGET = 'ibm_brisbane'   # Backend de referencia para extraer modelo de ruido

    # --- Configuración de rutas ---
    output_path = os.path.expanduser(f"~/QuIET-Project/Resultados/results_noisy_qpe")
    os.makedirs(output_path, exist_ok=True)

    # --- Paso 1: Construcción del sistema ---
    print("--- PASO 1: CONSTRUYENDO MODELO Y CIRCUITO ---")
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    exact_energy = ising_model.solve_exact()
    qpe_circuit = ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
    print(f"   Energía exacta de referencia: {exact_energy:.6f}")

    # --- Paso 2: Configuración del simulador con ruido ---
    print("\n--- PASO 2: CONFIGURANDO SIMULADOR CON RUIDO ---")
    backend_real = None
    try:
        # Se conecta al servicio de IBM Quantum y carga el backend real
        service = QiskitRuntimeService(instance="QuIET-instance")
        backend_real = service.backend(BACKEND_TARGET)
        print(f"   ✅ Sesión iniciada. Usando modelo de ruido de: {backend_real.name}")

        # Se construye el modelo de ruido y se crea un simulador con él
        noise_model = NoiseModel.from_backend(backend_real)
        sim_noisy = AerSimulator(noise_model=noise_model)

    except Exception as e:
        # Si falla, se usa un simulador ideal (sin ruido)
        print(f"   ❌ No se pudo cargar el backend '{BACKEND_TARGET}'. Error: {e}")
        print("      Continuando con un simulador ideal sin ruido.")
        sim_noisy = AerSimulator()

    # --- Paso 3: Transpilación y ejecución ---
    print("\n--- PASO 3: TRANSPILANDO Y EJECUTANDO SIMULACIÓN ---")

    # Transpilación para el backend real → refleja conectividad y compuertas nativas
    print(f"   Transpilando el circuito para la arquitectura de '{backend_real.name}'...")
    qpe_circuit_transpiled = transpile(qpe_circuit, backend=backend_real)

    # Guardado del circuito transpiliado (documentación del experimento)
    print("   Guardando diagrama del circuito transpiliado...")
    fig_circuit = qpe_circuit_transpiled.draw('mpl', style='clifford', fold=-1)
    fig_circuit.suptitle(f"Circuito Transpilado para {backend_real.name}", fontsize=16)
    circuit_filename = os.path.join(output_path, "Diagrama_circuito_transpilado.png")
    fig_circuit.savefig(circuit_filename)

    # Ejecución en el simulador con ruido
    print("   Ejecutando circuito en el simulador con ruido...")
    result = sim_noisy.run(qpe_circuit_transpiled, shots=SHOTS).result()
    counts = result.get_counts()
    print(f"✅ Simulación completada con {SHOTS} shots.")

    # --- Paso 4: Análisis ---
    print("\n--- PASO 4: ANÁLISIS DE RESULTADOS ---")
    analyze_qpe_results(counts, exact_energy, QPE_QUBITS, ising_model.t_evolution)

    # --- Paso 5: Visualización ---
    print("\n--- PASO 5: GENERANDO Y GUARDANDO HISTOGRAMA ---")
    fig_hist = plot_histogram(
        counts,
        number_to_keep=20,   # Se muestran más resultados por el ruido
        sort='value_desc',
        title=f"Resultados Simulación Ruidosa ({backend_real.name})"
    )
    hist_filename = os.path.join(output_path, "Histograma_resultados_ruidoso.png")
    fig_hist.savefig(hist_filename)
    print(f"   ✅ Gráficos guardados en: {output_path}")

# --- Punto de entrada ---
if __name__ == '__main__':
    main()
