# =================================================================
# execution_noisy_qpe.py
#
# Simulación del algoritmo de Estimación de Fase Cuántica (QPE)
# en el Modelo de Ising, utilizando un modelo de ruido realista
# calibrado a partir de un dispositivo real de IBM Quantum.
#
# Este script es fundamental para contrastar el rendimiento ideal
# con el rendimiento en un entorno ruidoso, lo cual es característico
# de los dispositivos NISQ (Noisy Intermediate-Scale Quantum).
# =================================================================

# --- 1. LIBRERÍAS Y MÓDULOS ---
# Importamos las clases y funciones necesarias para la ejecución.
from src.ising_system import IsingSystem               # Clase que encapsula el Hamiltoniano de Ising y el circuito QPE.
import matplotlib.pyplot as plt                        # Herramienta para la creación de gráficos, como el histograma de resultados.
from qiskit_ibm_runtime import QiskitRuntimeService    # Conecta el script al servicio de IBM Quantum para acceder a los backends.
from qiskit_aer import AerSimulator                    # Simulador de Qiskit con capacidad para modelar ruido.
from qiskit_aer.noise import NoiseModel                # Clase para construir un modelo de ruido a partir de un backend real.
from qiskit.visualization import plot_histogram        # Genera un histograma a partir de los conteos de medición.
from qiskit import transpile                           # Optimiza el circuito para que se adapte a la topología y puertas de un hardware específico.
import numpy as np                                     # Proporciona funciones matemáticas para cálculos.
import os                                              # Permite interactuar con el sistema de archivos para guardar resultados.


# --- 2. FUNCIÓN DE ANÁLISIS DE RESULTADOS ---
def analyze_qpe_results(counts, exact_energy, qpe_qubits, t_evolution):
    """
    Analiza los resultados de la simulación con ruido y muestra un reporte.

    Args:
        counts (dict): Diccionario de conteos de mediciones {bitstring: ocurrencias}.
        exact_energy (float): Energía exacta de referencia calculada de forma clásica.
        qpe_qubits (int): Número de qubits de evaluación usados en QPE.
        t_evolution (float): Tiempo de evolución (t) del Hamiltoniano.
    """

    # --- Procesamiento de resultados ---
    bitstring_max = max(counts, key=counts.get)     # Identifica el bitstring con la mayor cantidad de mediciones.
    total_shots = sum(counts.values())              # Suma todos los conteos para obtener el total de 'shots'.
    prob_max = counts[bitstring_max] / total_shots  # Calcula la probabilidad del bitstring más frecuente.

    # --- Conversión del bitstring a energía ---
    # Este mapeo es una parte clave del algoritmo QPE, transformando la fase binaria a un valor físico.
    phase_decimal = int(bitstring_max, 2)                  # Convierte el bitstring binario a su valor decimal.
    phi_raw = phase_decimal / (2 ** qpe_qubits)            # Normaliza la fase cruda al rango [0, 1).
    phi_corrected = ((phi_raw + 0.5) % 1) - 0.5            # Ajusta la fase al rango [-0.5, 0.5) para incluir energías negativas.
    estimated_energy = -(2 * np.pi * phi_corrected) / t_evolution # Aplica la fórmula de QPE para obtener la energía.

    # --- Cálculo de errores de estimación ---
    error_absoluto = abs(estimated_energy - exact_energy)
    error_porcentual = (error_absoluto / abs(exact_energy)) * 100 if abs(exact_energy) > 1e-12 else 0

    # --- Impresión del reporte en consola ---
    print("\n" + "="*60)
    print("       RESULTADOS DE LA SIMULACIÓN CON RUIDO")
    print("="*60)
    print(f"🔹 Energía Exacta (Clásica):         {exact_energy:12.8f}")
    print(f"🔹 Energía Estimada (QPE Ruidosa):   {estimated_energy:12.8f}")
    print(f"🔹 Error Porcentual:                 {error_porcentual:11.4f}%")
    print("="*60)

    # Detalle adicional del resultado.
    print(f"\n📈 Resultado Cuántico Detallado:")
    print(f"   Bitstring más probable: '{bitstring_max}' (p={prob_max:.4f})")
    print(f"   Fase corregida:         {phi_corrected:.6f} (fase cruda {phi_raw:.6f})")
    print(f"   Error absoluto:         {error_absoluto:.8f}")


# --- 3. SCRIPT PRINCIPAL ---
def main():
    """Flujo principal de ejecución del script con un modelo de ruido realista."""

    # --- Parámetros físicos y de simulación ---
    # Estos valores deben ser coherentes con la configuración del proyecto.
    N_SPINS = 2
    J_COUPLING = 0.9
    G_FIELD = 1.3
    QPE_QUBITS = 4
    SHOTS = 8192
    BACKEND_TARGET = 'ibm_brisbane'   # Backend de referencia para extraer el modelo de ruido.

    # --- Configuración de rutas y creación de directorios ---
    output_path = os.path.expanduser(f"~/QuIET-Project/Resultados/results_noisy_qpe")
    os.makedirs(output_path, exist_ok=True)
    print(f"📁 Los resultados se guardarán en: {output_path}")

    # --- Paso 1: Construcción del sistema ---
    print("\n--- PASO 1: CONSTRUYENDO MODELO Y CIRCUITO ---")
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    exact_energy = ising_model.solve_exact()
    qpe_circuit = ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
    print(f"   Energía exacta de referencia: {exact_energy:.6f}")

    # --- Paso 2: Configuración del simulador con ruido ---
    print("\n--- PASO 2: CONFIGURANDO SIMULADOR CON RUIDO ---")
    backend_real = None
    try:
        # Se conecta al servicio de IBM Quantum y carga el backend real.
        # Esto es necesario para obtener un modelo de ruido realista del dispositivo.
        service = QiskitRuntimeService(instance="QuIET-instance")
        backend_real = service.backend(BACKEND_TARGET)
        print(f"   ✅ Sesión iniciada. Usando modelo de ruido de: {backend_real.name}")

        # Se construye el modelo de ruido y se crea un simulador con él.
        noise_model = NoiseModel.from_backend(backend_real)
        sim_noisy = AerSimulator(noise_model=noise_model)

    except Exception as e:
        # Si falla la conexión o el backend, se emite un error y se usa un simulador ideal como alternativa.
        print(f"   ❌ No se pudo cargar el backend '{BACKEND_TARGET}'. Error: {e}")
        print("      Continuando con un simulador ideal sin ruido.")
        sim_noisy = AerSimulator()

    # --- Paso 3: Transpilación y ejecución ---
    print("\n--- PASO 3: TRANSPILANDO Y EJECUTANDO SIMULACIÓN ---")

    # Transpilación para el backend real: adapta el circuito para la conectividad y las puertas nativas del dispositivo.
    print(f"   Transpilando el circuito para la arquitectura de '{backend_real.name}'...")
    # El nivel de optimización 3 es el más agresivo para reducir la profundidad del circuito y mitigar el ruido.
    qpe_circuit_transpiled = transpile(qpe_circuit, backend=backend_real, optimization_level=3)

    # Guarda el diagrama del circuito transpiliado para la documentación.
    print("   Guardando diagrama del circuito transpiliado...")
    fig_circuit = qpe_circuit_transpiled.draw('mpl', style='clifford', fold=-1)
    fig_circuit.suptitle(f"Circuito Transpilado para {backend_real.name}", fontsize=16)
    circuit_filename = os.path.join(output_path, "Diagrama_circuito_transpilado.png")
    fig_circuit.savefig(circuit_filename)

    # Ejecuta el circuito en el simulador con ruido.
    print("   Ejecutando circuito en el simulador con ruido...")
    result = sim_noisy.run(qpe_circuit_transpiled, shots=SHOTS).result()
    counts = result.get_counts()
    print(f"✅ Simulación completada con {SHOTS} shots.")

    # --- Paso 4: Análisis de resultados ---
    print("\n--- PASO 4: ANÁLISIS DE RESULTADOS ---")
    analyze_qpe_results(counts, exact_energy, QPE_QUBITS, ising_model.t_evolution)

    # --- Paso 5: Visualización y guardado de datos ---
    print("\n--- PASO 5: GENERANDO Y GUARDANDO HISTOGRAMA ---")
    fig_hist = plot_histogram(
        counts,
        number_to_keep=20,   # Se muestran más resultados para visualizar la dispersión causada por el ruido.
        sort='value_desc',
        title=f"Resultados Simulación Ruidosa ({backend_real.name})"
    )
    hist_filename = os.path.join(output_path, "Histograma_resultados_ruidoso.png")
    fig_hist.savefig(hist_filename)
    print(f"   ✅ Gráficos guardados en: {output_path}")

# --- Punto de entrada del script ---
if __name__ == '__main__':
    main()