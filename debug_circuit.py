# =================================================================
# debug_circuit.py (Versión Optimizada y Corregida)
# Script de diagnóstico para construir, visualizar y ejecutar una
# simulación ideal del circuito QPE, verificando su integridad.
# =================================================================

# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem
import matplotlib.pyplot as plt
from qiskit_aer.primitives import Sampler
from qiskit.visualization import plot_histogram
import numpy as np

# --- 2. SCRIPT PRINCIPAL ---
def main():
    """Flujo de ejecución principal del script de depuración."""
    # --- PARÁMETROS DE PRUEBA ---
    N_SPINS = 2
    J_COUPLING = 1.0
    G_FIELD = 1.0
    QPE_QUBITS = 4
    SHOTS = 4096

    try:
        # --- PASO 1: CONSTRUIR MODELO Y CIRCUITO ---
        print("--- PASO 1: CONSTRUYENDO MODELO Y CIRCUITO ---")
        ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
        qpe_circuit = ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
        exact_energy = ising_model.solve_exact()
        
        print("\n📊 Información Estructural del Circuito:")
        print(f"   Qubits totales: {qpe_circuit.num_qubits}, Profundidad: {qpe_circuit.depth()}")

        # --- PASO 2: EJECUTAR SIMULACIÓN DE PRUEBA ---
        print("\n--- PASO 2: EJECUTANDO SIMULACIÓN IDEAL DE PRUEBA ---")
        sampler = Sampler()
        result = sampler.run([qpe_circuit], shots=SHOTS).result()
        distribution = result.quasi_dists[0]
        print("✅ Simulación de prueba completada.")

        # --- PASO 3: ANÁLISIS RÁPIDO DEL RESULTADO ---
        print("\n--- PASO 3: ANÁLISIS DEL RESULTADO DE PRUEBA ---")
        probs = distribution.binary_probabilities()
        bitstring_max = max(probs, key=probs.get)
        
        # Se calcula la energía a partir del resultado de la simulación.
        phase_decimal = int(bitstring_max, 2)
        phi_raw = phase_decimal / (2 ** QPE_QUBITS)
        phi_corrected = ((phi_raw + 0.5) % 1) - 0.5
        estimated_energy = (2 * np.pi * phi_corrected) / ising_model.t_evolution

        print(f"   Energía Exacta:   {exact_energy:.6f}")
        print(f"   Energía Estimada: {estimated_energy:.6f}")
        print(f"   Bitstring más probable: '{bitstring_max}'")

        # --- PASO 4: VISUALIZACIÓN ---
        print("\n--- PASO 4: GENERANDO GRÁFICOS DE DEPURACIÓN ---")
        # Gráfico 1: Diagrama del circuito. Se usa el estilo 'clifford' que es robusto.
        fig_circuit = qpe_circuit.draw('mpl', style='clifford')
        fig_circuit.suptitle("Diagrama del Circuito (Debug)", fontsize=16)
        
        # Gráfico 2: Histograma de resultados.
        plot_histogram(
            distribution,
            title="Resultados de la Simulación Ideal (Debug)"
        )
        
        print("✅ Gráficos listos. Mostrando ventanas...")
        plt.show()

    except Exception as e:
        print(f"❌ Error durante la ejecución: {e}")
        import traceback
        traceback.print_exc()

# --- PUNTO DE ENTRADA ---
if __name__ == '__main__':
    main()