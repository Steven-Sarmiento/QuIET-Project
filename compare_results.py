# =================================================================
# compare_results.py (Versión Comparativa Final)
# Compara los resultados de las simulaciones ideal, ruidosa y de
# hardware real contra el valor teórico exacto.
# =================================================================

"""
-------------------------------------------------------------------
CÓMO USAR ESTE SCRIPT:
-------------------------------------------------------------------

1.  EJECUTA TUS TRES EXPERIMENTOS:
    Ejecuta `execution_qpe.py`, `execution_noisy_qpe.py` y
    `execution_real_qpe.py` para obtener los resultados.

2.  OBTÉN LOS TRES BITSTRINGS RESULTANTES:
    De la salida de cada script, anota el 'Bitstring más probable'.

3.  CONFIGURA ESTE SCRIPT:
    a) Asegúrate de que los PARÁMETROS DEL SISTEMA (J, g, etc.)
       coincidan con los de tus experimentos.
    b) Pega cada bitstring en la variable correspondiente en la
       sección de RESULTADOS EXPERIMENTALES.

4.  EJECUTA EL ANÁLISiS:
    $ python compare_results.py
"""

# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem
import numpy as np

# --- 2. FUNCIÓN AUXILIAR ---
def calculate_energy_from_bitstring(bitstring: str, qpe_qubits: int, t_evolution: float) -> float:
    """Convierte un bitstring medido en un valor de energía."""
    phase_decimal = int(bitstring, 2)
    phi_raw = phase_decimal / (2 ** qpe_qubits)
    phi_corrected = ((phi_raw + 0.5) % 1) - 0.5
    energy = (2 * np.pi * phi_corrected) / t_evolution
    return energy

# --- 3. SCRIPT PRINCIPAL ---
def main():
    """Flujo de ejecución principal del script de análisis."""
    
    # --- PARÁMETROS DEL SISTEMA ---
    # Asegúrate de que estos valores coincidan con los de tus experimentos.
    N_SPINS = 2
    J_COUPLING = 0.9
    G_FIELD = 1.3
    QPE_QUBITS = 4

    # --- RESULTADOS EXPERIMENTALES A COMPARAR ---
    # Pega aquí el bitstring más probable de cada una de tus ejecuciones.
    BITSTRING_IDEAL = '0111'
    BITSTRING_RUIDOSO = '0111'
    BITSTRING_REAL = '1000'

    # --- PASO 1: CALCULAR VALORES TEÓRICOS DE REFERENCIA ---
    print("--- PASO 1: CALCULANDO VALOR TEÓRICO DE REFERENCIA ---")
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
    exact_energy = ising_model.solve_exact()
    t_evolution = ising_model.t_evolution
    print(f"   🎯 Energía Teórica (Exacta): {exact_energy:.8f}")

    # --- PASO 2: CALCULAR ENERGÍAS DE CADA BITSTRING ---
    print("\n--- PASO 2: CALCULANDO ENERGÍAS EXPERIMENTALES ---")
    energy_ideal = calculate_energy_from_bitstring(BITSTRING_IDEAL, QPE_QUBITS, t_evolution)
    energy_ruidoso = calculate_energy_from_bitstring(BITSTRING_RUIDOSO, QPE_QUBITS, t_evolution)
    energy_real = calculate_energy_from_bitstring(BITSTRING_REAL, QPE_QUBITS, t_evolution)
    print("   ✅ Energías calculadas para los tres casos.")

    # --- PASO 3: REPORTE COMPARATIVO FINAL ---
    print("\n" + "="*70)
    print("                 REPORTE COMPARATIVO DE RESULTADOS")
    print("="*70)
    print(f"🎯 Energía Teórica (Exacta): {exact_energy:12.8f}\n")
    print(f"{'Fuente del Resultado':<22} | {'Bitstring Medido':<18} | {'Energía Estimada':<20} | {'Error (%)'}")
    print("-" * 70)
    
    # Fila para la Simulación Ideal
    error_ideal = (abs(energy_ideal - exact_energy) / abs(exact_energy)) * 100
    print(f"{'✅ Simulación Ideal':<22} | {' ' + BITSTRING_IDEAL:<18} | {energy_ideal:<20.8f} | {error_ideal:>5.2f}%")
    
    # Fila para la Simulación Ruidosa
    error_ruidoso = (abs(energy_ruidoso - exact_energy) / abs(exact_energy)) * 100
    print(f"{'⛈️ Simulación Ruidosa':<22} | {' ' + BITSTRING_RUIDOSO:<18} | {energy_ruidoso:<20.8f} | {error_ruidoso:>5.2f}%")
    
    # Fila para el Hardware Real
    error_real = (abs(energy_real - exact_energy) / abs(exact_energy)) * 100
    print(f"{'🔬 Hardware Real':<22} | {' ' + BITSTRING_REAL:<18} | {energy_real:<20.8f} | {error_real:>5.2f}%")
    
    print("=" * 70)

    # --- PASO 4: ANÁLISIS TEÓRICO INVERSO ---
    expected_phase_corrected = (exact_energy * t_evolution) / (2 * np.pi)
    expected_phase_raw = (expected_phase_corrected + 1) % 1
    expected_decimal = int(round(expected_phase_raw * (2**QPE_QUBITS)))
    expected_bitstring = format(expected_decimal, f'0{QPE_QUBITS}b')
    print("\n🔍 Análisis Teórico Inverso:")
    print(f"   En un mundo ideal, el bitstring más cercano a la energía exacta")
    print(f"   hubiera sido '{expected_bitstring}'.")


# --- PUNTO DE ENTRADA DEL SCRIPT ---
if __name__ == '__main__':
    main()