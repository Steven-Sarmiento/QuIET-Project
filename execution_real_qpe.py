# =================================================================
# execution_real_qpe.py (Versión Final y Optimizada)
# Ejecuta el QPE en un computador cuántico real de IBM, recupera
# los resultados y realiza un análisis cuantitativo del impacto del ruido.
# =================================================================

# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem
import matplotlib.pyplot as plt
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler
from qiskit.visualization import plot_histogram
from qiskit import transpile
import numpy as np
import json

# --- 2. FUNCIÓN DE ANÁLISIS PARA RESULTADOS REALES ---
def analyze_real_results(counts, exact_energy, qpe_qubits, t_evolution):
    """
    Analiza los resultados de una ejecución en hardware real y muestra un reporte.
    """
    if not counts:
        print("❌ No se recibieron resultados (counts) del trabajo.")
        return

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

    # --- Impresión del reporte final ---
    print("\n" + "="*60)
    print("         ANÁLISIS CUANTITATIVO DE RESULTADOS REALES")
    print("="*60)
    print(f"🔹 Energía Exacta (Clásica):         {exact_energy:10.6f}")
    print(f"🔹 Energía Estimada (Hardware):    {estimated_energy:10.6f}")
    print(f"📊 Error Porcentual:                 {error_porcentual:9.2f}%")
    print("="*60)
    print(f"\n📈 Detalles de la Medición:")
    print(f"   Bitstring más probable: '{bitstring_max}' (probabilidad {prob_max:.3f})")
    print(f"   Error absoluto:         {error_absoluto:.6f}")

# --- 3. SCRIPT PRINCIPAL ---
def main():
    """Flujo de ejecución principal del script."""
    # --- PARÁMETROS DEL EXPERIMENTO ---
    N_SPINS = 2
    J_COUPLING = 1.0
    G_FIELD = 1.0
    QPE_QUBITS = 4
    SHOTS = 8192
    BACKEND_NAME = 'ibm_brisbane'

    # --- PASO 1: INICIAR SESIÓN EN IBM QUANTUM ---
    print("--- PASO 1: INICIANDO SESIÓN EN IBM QUANTUM ---")
    try:
        service = QiskitRuntimeService(instance="QuIET-instance")
        print(f"   ✅ Sesión iniciada correctamente.")
    except Exception as e:
        print(f"   ❌ No se pudo iniciar sesión. Error: {e}")
        return

    # --- PASO 2: CONSTRUIR MODELO Y CIRCUITO ---
    print("\n--- PASO 2: CONSTRUYENDO MODELO Y CIRCUITO QPE ---")
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    exact_energy = ising_model.solve_exact()
    qpe_circuit = ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
    print(f"   Energía exacta de referencia: {exact_energy:.6f}")

    # --- PASO 3: CONFIGURAR Y ENVIAR TRABAJO A HARDWARE ---
    print(f"\n--- PASO 3: EJECUTANDO TRABAJO EN '{BACKEND_NAME}' ---")
    try:
        backend = service.backend(BACKEND_NAME)
        print(f"   Transpilando circuito para '{backend.name}'...")
        isa_circuit = transpile(qpe_circuit, backend=backend)
        
        print(f"   Enviando trabajo con {SHOTS} shots...")
        sampler = Sampler(mode=backend)
        job = sampler.run([isa_circuit], shots=SHOTS)
        print(f"   ✅ Trabajo enviado exitosamente. ID: {job.job_id()}")
    except Exception as e:
        print(f"   ❌ Error al configurar o enviar el trabajo. Error: {e}")
        return

    # --- PASO 4: ESPERAR Y RECUPERAR RESULTADOS ---
    print("\n--- PASO 4: ESPERANDO RESULTADOS DEL HARDWARE ---")
    print("   (Esto puede tardar varios minutos. Puedes monitorear el trabajo en IBM Quantum)")
    result = job.result()
        
    # Se accede a los conteos a través del registro clásico "c" que nombramos en IsingSystem.
    counts = result[0].data.c.get_counts()
        
    print("   ✅ ¡Trabajo completado y resultados recibidos!")

    # Se guardan los conteos crudos en un archivo para futura referencia.
    with open(f"results_real_{job.job_id()}.json", "w") as f:
        json.dump(counts, f, indent=2)

    # --- PASO 5: ANALIZAR RESULTADOS ---
    print("\n--- PASO 5: ANALIZANDO RESULTADOS ---")
    analyze_real_results(
        counts=counts,
        exact_energy=exact_energy,
        qpe_qubits=QPE_QUBITS,
        t_evolution=ising_model.t_evolution
    )

    # --- PASO 6: VISUALIZAR RESULTADOS ---
    print("\n--- PASO 6: GENERANDO HISTOGRAMA FINAL ---")
    plot_histogram(
        counts,
        number_to_keep=15, # Mostramos más barras debido al ruido del hardware
        sort='value_desc',
        title=f"Resultados de Hardware Real: '{backend.name}'"
    )
    print("   ✅ Gráfico listo. Mostrando ventana...")
    plt.show()

# --- PUNTO DE ENTRADA DEL SCRIPT ---
if __name__ == '__main__':
    main()