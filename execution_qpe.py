# =================================================================
# execution_qpe.py (Versión Optimizada)
# Simulación ideal de Estimación de Fase Cuántica (QPE) para el
# Modelo de Ising, con análisis y visualización de resultados.
# =================================================================

# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem
from qiskit_aer.primitives import Sampler
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt
import numpy as np

# --- 2. FUNCIÓN DE ANÁLISIS ---
def analyze_qpe_results(distribution, exact_energy, qpe_qubits, t_evolution):
    """
    Analiza los resultados de una simulación QPE y muestra un reporte detallado.

    Args:
        distribution: Objeto de distribución de resultados de Qiskit.
        exact_energy (float): Valor exacto de la energía para comparación.
        qpe_qubits (int): Número de qubits de evaluación usados.
        t_evolution (float): Tiempo de evolución 't' usado en el circuito.
    """
    # Se extraen las probabilidades en formato de diccionario.
    probs = distribution.binary_probabilities()
    # Se encuentra el bitstring con la probabilidad más alta.
    bitstring_max = max(probs, key=probs.get)
    prob_max = probs[bitstring_max]

    # --- Conversión del bitstring a energía ---
    phase_decimal = int(bitstring_max, 2)
    phi_raw = phase_decimal / (2 ** qpe_qubits)
    # Se corrige la fase al rango [-0.5, 0.5) para un mapeo unívoco a la energía.
    phi_corrected = ((phi_raw + 0.5) % 1) - 0.5
    estimated_energy = (2 * np.pi * phi_corrected) / t_evolution

    # --- Impresión del reporte principal ---
    print("\n" + "="*60)
    print("           RESULTADOS DE LA SIMULACIÓN IDEAL")
    print("="*60)
    print(f"🔹 Energía Exacta (Clásica):     {exact_energy:10.6f}")
    print(f"🔹 Energía Estimada (Cuántica):  {estimated_energy:10.6f}")
    print(f"🔹 Diferencia Absoluta:          {abs(exact_energy - estimated_energy):10.6f}")
    print("="*60)
    print(f"\n📈 Resultado Cuántico Detallado:")
    print(f"   Bitstring más probable: '{bitstring_max}' (con probabilidad {prob_max:.3f})")
    print(f"   Fase corregida:         {phi_corrected:.4f} (a partir de fase cruda {phi_raw:.4f})")
    
    # --- Impresión del top 5 de resultados ---
    print(f"\n📋 Top 5 resultados medidos:")
    top_results = sorted(probs.items(), key=lambda x: x[1], reverse=True)[:5]
    for i, (bitstring, prob) in enumerate(top_results, 1):
        # Se repite el cálculo para cada uno de los 5 mejores.
        phase_dec_i = int(bitstring, 2)
        phi_raw_i = phase_dec_i / (2 ** qpe_qubits)
        phi_corr_i = ((phi_raw_i + 0.5) % 1) - 0.5
        energy_val = (2 * np.pi * phi_corr_i) / t_evolution
        print(f"   {i}. '{bitstring}' (prob={prob:.3f}) → E = {energy_val:7.4f}")

# --- 3. SCRIPT PRINCIPAL ---
def main():
    """Flujo de ejecución principal del script."""
    # --- PARÁMETROS DE LA SIMULACIÓN ---
    N_SPINS = 2
    J_COUPLING = 1.0
    G_FIELD = 1.0
    QPE_QUBITS = 4
    SHOTS = 8192

    # --- PASO 1: INICIALIZACIÓN DEL SISTEMA ---
    print("--- PASO 1: INICIALIZACIÓN DEL SISTEMA ---")
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    exact_energy = ising_model.solve_exact()
    print(f"   Energía exacta calculada: {exact_energy:.6f}")

    # --- PASO 2: CONSTRUCCIÓN DEL CIRCUITO CUÁNTICO ---
    print("\n--- PASO 2: CONSTRUCCIÓN DEL CIRCUITO QPE ---")
    qpe_circuit = ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
    
    # --- PASO 3: EJECUCIÓN DE LA SIMULACIÓN IDEAL ---
    print("\n--- PASO 3: EJECUCIÓN DE LA SIMULACIÓN ---")
    sampler = Sampler()
    result = sampler.run([qpe_circuit], shots=SHOTS).result()
    # Se extraen los resultados usando el método correcto para qiskit-aer
    distribution = result.quasi_dists[0]
    print(f"✅ Simulación completada con {SHOTS} shots.")

    # --- PASO 4: ANÁLISIS DE RESULTADOS ---
    print("\n--- PASO 4: ANÁLISIS DE RESULTADOS ---")
    analyze_qpe_results(
        distribution=distribution,
        exact_energy=exact_energy,
        qpe_qubits=QPE_QUBITS,
        t_evolution=ising_model.t_evolution # Se usa el 't' guardado en el modelo
    )

    # --- PASO 5: VISUALIZACIÓN ---
    print("\n--- PASO 5: GENERANDO VISUALIZACIONES ---")
    # Se crean las figuras primero
    # --- CAMBIO: Se reemplaza el estilo 'iqx' por 'clifford' ---
    fig_circuit = qpe_circuit.draw('mpl', style='clifford')
    fig_circuit.suptitle("Diagrama del Circuito QPE", fontsize=16)

    fig_hist = plot_histogram(
        distribution,
        number_to_keep=10,
        sort='value_desc',
        title="Resultados de la Simulación Ideal"
    )

    # Se muestran todas las figuras al final para evitar errores
    print("✅ Gráficos listos. Mostrando ventanas...")
    plt.show()

# --- PUNTO DE ENTRADA DEL SCRIPT ---
if __name__ == '__main__':
    main()