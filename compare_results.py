# =================================================================
# compare_results.py (Final Optimized Version)
# Realiza un análisis cuantitativo manual de un resultado experimental
# específico (bitstring) y lo compara con el valor teórico exacto.
# =================================================================

# =================================================================
# CÓMO USAR ESTE SCRIPT
# =================================================================

"""
Este script es una herramienta de ANÁLISIS POST-MORTEM. No ejecuta
simulaciones ni se conecta a la red. Su único propósito es tomar un 
resultado específico (un bitstring) que ya obtuviste de una ejecución 
en hardware real y analizarlo en profundidad.

Imagina que es un laboratorio forense para tus resultados cuánticos.

-------------------------------------------------------------------
FLUJO DE TRABAJO TÍPICO:
-------------------------------------------------------------------

1.  **EJECUTA EL EXPERIMENTO PRINCIPAL:**
    Primero, ejecuta el script `execution_real_qpe.py` para enviar un
    trabajo al hardware de IBM y obtener un resultado.

2.  **OBTÉN EL BITSTRING RESULTANTE:**
    De la salida del script anterior (en la terminal o en el archivo .json),
    anota el 'Bitstring más probable' que midió el hardware.
    (Ejemplo: '0111').

3.  **CONFIGURA ESTE SCRIPT:**
    Abre este archivo (`compare_results.py`) y haz dos cosas:
    a) Asegúrate de que los PARÁMETROS DEL SISTEMA (N_SPINS, J_COUPLING, 
       G_FIELD, QPE_QUBITS) coincidan EXACTAMENTE con los del experimento
       que acabas de ejecutar.
    b) Cambia el valor de la variable `most_probable_bitstring`
       por el que anotaste en el paso anterior.

4.  **EJECUTA EL ANÁLISIS:**
    Guarda los cambios y ejecuta este script desde la terminal:
    $ python compare_results.py

5.  **INTERPRETA EL REPORTE:**
    El script te mostrará una comparación directa entre la energía
    calculada a partir de tu resultado experimental y la energía
    teórica perfecta. Además, te dirá cuál debería haber sido
    el bitstring ideal en un mundo sin ruido.
"""


# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem
import numpy as np

# --- 2. SCRIPT PRINCIPAL ---
def main():
    """Flujo de ejecución principal del script de análisis."""
    # --- PARÁMETROS DEL SISTEMA ---
    N_SPINS = 2
    J_COUPLING = 0.9
    G_FIELD = 1.3
    QPE_QUBITS = 4

    # --- RESULTADO EXPERIMENTAL A ANALIZAR ---
    # Este es el valor que obtuviste de la ejecución en hardware real.
    # Cámbialo para analizar diferentes resultados.
    most_probable_bitstring = '1001' 

    # --- PASO 1: INICIALIZAR EL SISTEMA TEÓRICO ---
    # Al crear el modelo, se calculan todos los parámetros teóricos necesarios.
    print("--- PASO 1: CALCULANDO VALORES TEÓRICOS DE REFERENCIA ---")
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    # Es necesario llamar a `build_qpe_circuit` para que se calcule el `t_evolution` correcto.
    ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
    exact_energy = ising_model.solve_exact()
    t_evolution = ising_model.t_evolution
    print(f"   Energía exacta: {exact_energy:.6f}")
    print(f"   Tiempo de evolución 't' consistente: {t_evolution:.4f}")

    # --- PASO 2: ANÁLISIS DEL RESULTADO EXPERIMENTAL ---
    print("\n--- PASO 2: ANALIZANDO EL RESULTADO DEL HARDWARE ---")
    # Se convierte el bitstring medido en un valor de energía.
    phase_decimal = int(most_probable_bitstring, 2)
    phi_raw = phase_decimal / (2 ** QPE_QUBITS)
    phi_corrected = ((phi_raw + 0.5) % 1) - 0.5
    experimental_energy = (2 * np.pi * phi_corrected) / t_evolution
    print(f"   Bitstring medido: '{most_probable_bitstring}' → Fase corregida: {phi_corrected:.4f}")
    print(f"   Energía experimental calculada: {experimental_energy:.6f}")

    # --- PASO 3: REPORTE DE COMPARACIÓN ---
    error_absoluto = abs(exact_energy - experimental_energy)
    error_porcentual = (error_absoluto / abs(exact_energy)) * 100

    print("\n" + "="*55)
    print("         REPORTE DE ANÁLISIS CUANTITATIVO")
    print("="*55)
    print(f"  Energía Teórica (Exacta):      {exact_energy:10.6f}")
    print(f"  Energía Experimental (Hardware): {experimental_energy:10.6f}")
    print("-" * 55)
    print(f"  Error Absoluto:                {error_absoluto:10.6f}")
    print(f"  Error Porcentual:              {error_porcentual:9.2f}%")
    print("="*55)
    
    # --- PASO 4: ANÁLISIS TEÓRICO INVERSO ---
    # ¿Qué bitstring deberíamos haber medido en un mundo ideal?
    expected_phase_corrected = (exact_energy * t_evolution) / (2 * np.pi)
    # Se mapea de vuelta al rango [0, 1) para encontrar el bitstring.
    expected_phase_raw = (expected_phase_corrected + 1) % 1
    expected_decimal = int(round(expected_phase_raw * (2**QPE_QUBITS)))
    # Se formatea a 4 bits (ej. 7 -> '0111')
    expected_bitstring = format(expected_decimal, f'0{QPE_QUBITS}b')

    print("\n🔍 Análisis Teórico Inverso:")
    print(f"   Para la energía exacta E={exact_energy:.4f}, la fase esperada")
    print(f"   era φ={expected_phase_raw:.4f}, que corresponde al bitstring '{expected_bitstring}'.")

# --- PUNTO DE ENTRADA DEL SCRIPT ---
if __name__ == '__main__':
    main()