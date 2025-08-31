# =================================================================
# execution_qpe.py
#
# Simulación ideal del algoritmo de Estimación de Fase Cuántica (QPE)
# aplicado al Modelo de Ising. Este script está diseñado para
# ejecutarse en un simulador local sin considerar los efectos del ruido.
# =================================================================

# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem            # Módulo para definir el sistema de Ising y construir el circuito QPE.
from qiskit_aer.primitives import Sampler           # Utiliza el simulador de Qiskit Aer para una simulación ideal.
from qiskit.visualization import plot_histogram     # Función para generar y guardar el histograma de resultados.
import numpy as np                                  # Librería para operaciones matemáticas, como el uso de pi.
import os                                           # Módulo para gestionar rutas de archivos y directorios.


# --- 2. FUNCIÓN DE ANÁLISIS ---
def analyze_qpe_results(distribution, exact_energy, qpe_qubits, t_evolution):
    """
    Analiza los resultados de una simulación QPE ideal y muestra un reporte.

    Args:
        distribution: Distribución de probabilidades obtenida de la simulación.
        exact_energy (float): Energía del estado fundamental calculada de forma clásica.
        qpe_qubits (int): Número de qubits de evaluación utilizados en el QPE.
        t_evolution (float): Tiempo de evolución (t) del Hamiltoniano.
    """

    # --- Procesamiento de la distribución de probabilidades ---
    probs = distribution.binary_probabilities()  # Convierte la distribución a un diccionario {bitstring: probabilidad}.
    bitstring_max = max(probs, key=probs.get)    # Encuentra el bitstring con la probabilidad más alta.
    prob_max = probs[bitstring_max]              # Obtiene la probabilidad asociada a ese bitstring.

    # --- Conversión del bitstring a energía estimada ---
    # Este proceso es fundamental para interpretar el resultado del QPE.
    phase_decimal = int(bitstring_max, 2)              # Convierte el bitstring binario a su valor decimal.
    phi_raw = phase_decimal / (2 ** qpe_qubits)        # Normaliza el valor decimal para obtener la fase en el rango [0,1).
    phi_corrected = ((phi_raw + 0.5) % 1) - 0.5        # Mapea la fase al rango [-0.5, 0.5) para manejar energías negativas.
    estimated_energy = -(2 * np.pi * phi_corrected) / t_evolution  # Calcula la energía usando la fórmula de QPE.

    # --- Impresión del reporte principal ---
    print("\n" + "="*60)
    print("           RESULTADOS DE LA SIMULACIÓN IDEAL")
    print("="*60)
    print(f"🔹 Energía Exacta (Clásica):     {exact_energy:10.6f}")
    print(f"🔹 Energía Estimada (Cuántica):  {estimated_energy:10.6f}")
    print(f"🔹 Diferencia Absoluta:          {abs(exact_energy - estimated_energy):10.6f}")
    print("="*60)

    # --- Información sobre el bitstring dominante ---
    print(f"\n📈 Resultado Cuántico Detallado:")
    print(f"   Bitstring más probable: '{bitstring_max}' (p={prob_max:.3f})")
    print(f"   Fase corregida:         {phi_corrected:.4f} (fase cruda {phi_raw:.4f})")

    # --- Top 5 resultados más probables (corregido) ---
    print(f"\n📋 Top 5 resultados medidos:")
    top_results = sorted(probs.items(), key=lambda x: x[1], reverse=True)[:5]
    for i, (bitstring, prob) in enumerate(top_results, 1):
        # Recalcular la energía para cada resultado usando la fórmula correcta con signo negativo.
        phase_dec_i = int(bitstring, 2)
        phi_raw_i = phase_dec_i / (2 ** qpe_qubits)
        phi_corr_i = ((phi_raw_i + 0.5) % 1) - 0.5
        energy_val = -(2 * np.pi * phi_corr_i) / t_evolution  # Corrección: se añadió el signo negativo.
        print(f"   {i}. '{bitstring}' (p={prob:.3f}) → E = {energy_val:7.4f}")


# --- 3. SCRIPT PRINCIPAL ---
def main():
    """Ejecución principal del flujo QPE para el modelo de Ising."""

    # --- Parámetros físicos y de simulación ---
    N_SPINS = 2        # Número de espines del modelo.
    J_COUPLING = 0.9   # Constante de acoplamiento.
    G_FIELD = 1.3      # Intensidad del campo magnético transversal.
    QPE_QUBITS = 4     # Número de qubits de evaluación.
    SHOTS = 8192       # Número de mediciones en la simulación.

    # --- Creación de la carpeta de resultados ---
    output_path = os.path.expanduser("~/QuIET-Project/Resultados/results_qpe")
    os.makedirs(output_path, exist_ok=True)

    # --- Paso 1: Inicialización del sistema ---
    print("--- PASO 1: INICIALIZACIÓN DEL SISTEMA ---")
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    exact_energy = ising_model.solve_exact()  # Calcula la energía exacta del sistema.
    print(f"   Energía exacta calculada: {exact_energy:.6f}")

    # --- Paso 2: Construcción del circuito ---
    print("\n--- PASO 2: CONSTRUCCIÓN DEL CIRCUITO CUÁNTICO ---")
    qpe_circuit = ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)

    # --- Paso 3: Simulación ---
    print("\n--- PASO 3: EJECUCIÓN DE LA SIMULACIÓN ---")
    sampler = Sampler() # Instancia el simulador ideal.
    result = sampler.run([qpe_circuit], shots=SHOTS).result()
    distribution = result.quasi_dists[0]  # Obtiene la distribución de resultados.
    print(f"✅ Simulación completada con {SHOTS} shots.")

    # --- Paso 4: Análisis ---
    print("\n--- PASO 4: ANÁLISIS DE RESULTADOS ---")
    analyze_qpe_results(distribution, exact_energy, QPE_QUBITS, ising_model.t_evolution)

    # --- Paso 5: Visualización y guardado ---
    print("\n--- PASO 5: GENERANDO Y GUARDANDO VISUALIZACIONES ---")

    # Guarda el diagrama del circuito.
    fig_circuit = qpe_circuit.draw('mpl', style='clifford')
    fig_circuit.suptitle("Diagrama del Circuito QPE (Ideal)", fontsize=16)
    circuit_filename = os.path.join(output_path, "Diagrama_circuito_ideal.png")
    fig_circuit.savefig(circuit_filename)
    print(f"   ✅ Diagrama del circuito guardado en: {circuit_filename}")

    # Guarda el histograma de resultados.
    probs_dict = distribution.binary_probabilities()
    fig_hist = plot_histogram(
        probs_dict,
        number_to_keep=10,
        sort='value_desc',
        title="Resultados de la Simulación Ideal"
    )
    hist_filename = os.path.join(output_path, "Histograma_resultados_ideal.png")
    fig_hist.savefig(hist_filename)
    print(f"   ✅ Histograma guardado en: {hist_filename}")

# --- Punto de entrada ---
if __name__ == '__main__':
    main()