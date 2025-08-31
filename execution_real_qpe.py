# =================================================================
# execution_real_qpe.py
#
# Este script ejecuta el algoritmo de Estimación de Fase Cuántica (QPE)
# en un computador cuántico real de IBM, recupera los resultados y
# realiza un análisis cuantitativo del impacto del ruido del hardware.
#
# El objetivo principal es validar el rendimiento del QPE en un
# entorno NISQ (Dispositivos Ruidosos de Escala Intermedia), contrastando
# los resultados obtenidos con los de simulaciones ideales y ruidosas.
# =================================================================

# --- 1. LIBRERÍAS Y MÓDULOS ---
# Importamos las clases y funciones necesarias.
from src.ising_system import IsingSystem                 # Clase que modela el sistema físico (Hamiltoniano de Ising) y construye el circuito QPE.
import matplotlib.pyplot as plt                          # Para la visualización de los datos (histogramas).
from qiskit_ibm_runtime import QiskitRuntimeService, Sampler  # Módulos para conectar con el servicio IBM Quantum y ejecutar trabajos.
from qiskit.visualization import plot_histogram          # Función de Qiskit para generar histogramas.
from qiskit import transpile                             # Herramienta para optimizar el circuito para un hardware específico.
import numpy as np                                       # Librería para operaciones numéricas.
import json                                              # Para guardar los resultados crudos en un archivo JSON.
import os                                                # Para manejar rutas de archivos y directorios.


# --- 2. FUNCIÓN DE ANÁLISIS PARA RESULTADOS REALES ---
def analyze_real_results(counts, exact_energy, qpe_qubits, t_evolution):
    """
    Analiza los resultados de una ejecución en hardware real y muestra un reporte detallado.

    Args:
        counts (dict): Diccionario con los conteos de mediciones {bitstring: ocurrencias}.
        exact_energy (float): Energía exacta de referencia calculada de forma clásica.
        qpe_qubits (int): Número de qubits de evaluación usados en el QPE.
        t_evolution (float): Tiempo de evolución (t) usado en el operador unitario U.
    """
    # Verificamos si se recibieron resultados. Un diccionario vacío indica un problema.
    if not counts:
        print("❌ No se recibieron resultados (counts) del trabajo. El trabajo pudo haber fallado.")
        return

    # Determinamos el bitstring más frecuente y su probabilidad.
    bitstring_max = max(counts, key=counts.get)
    total_shots = sum(counts.values())
    prob_max = counts[bitstring_max] / total_shots

    # --- Conversión del bitstring a energía ---
    # Esta es una parte crítica del algoritmo QPE.
    # 1. Convertimos el bitstring binario a un número decimal.
    phase_decimal = int(bitstring_max, 2)
    # 2. Normalizamos la fase al rango [0, 1).
    phi_raw = phase_decimal / (2 ** qpe_qubits)
    # 3. Corregimos la fase para mapearla al rango [-0.5, 0.5), lo que nos permite representar energías negativas.
    phi_corrected = ((phi_raw + 0.5) % 1) - 0.5
    # 4. Usamos la fórmula de QPE (E = -2πφ/t) para obtener la energía estimada.
    estimated_energy = -(2 * np.pi * phi_corrected) / t_evolution
    
    # --- Cálculo de errores ---
    error_absoluto = abs(estimated_energy - exact_energy)
    # Calculamos el error porcentual. Se incluye una validación para evitar división por cero.
    error_porcentual = (error_absoluto / abs(exact_energy)) * 100 if abs(exact_energy) > 1e-12 else 0

    # --- Impresión del reporte final ---
    # Se imprime un resumen claro de los resultados para la consola.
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
    # Definimos los parámetros del problema. Es crucial que estos coincidan con los usados en el artículo.
    N_SPINS = 2
    J_COUPLING = 0.9
    G_FIELD = 1.3
    QPE_QUBITS = 4
    SHOTS = 8192
    BACKEND_NAME = 'ibm_brisbane' # Backend de IBM Quantum donde se ejecutará el trabajo.

    # --- Se define y crea la carpeta para guardar los resultados ---
    output_dir = os.path.expanduser(f"~/QuIET-Project/Resultados/results_real_qpe")
    os.makedirs(output_dir, exist_ok=True)
    print(f"📁 Los resultados se guardarán en: {output_dir}")


    # --- PASO 1: INICIAR SESIÓN EN IBM QUANTUM ---
    print("\n--- PASO 1: INICIANDO SESIÓN EN IBM QUANTUM ---")
    try:
        # Usamos el servicio de Qiskit para conectarnos a nuestra cuenta en IBM.
        service = QiskitRuntimeService(instance="QuIET-instance")
        print(f"   ✅ Sesión iniciada correctamente.")
    except Exception as e:
        # Capturamos cualquier error en la conexión y terminamos el script.
        print(f"   ❌ No se pudo iniciar sesión. Error: {e}")
        return

    # --- PASO 2: CONSTRUIR MODELO Y CIRCUITO ---
    print("\n--- PASO 2: CONSTRUYENDO MODELO Y CIRCUITO QPE ---")
    # Instanciamos la clase que contiene la lógica del problema.
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)
    # Obtenemos la solución exacta para usarla como referencia.
    exact_energy = ising_model.solve_exact()
    # Construimos el circuito QPE para los parámetros dados.
    qpe_circuit = ising_model.build_qpe_circuit(num_evaluation_qubits=QPE_QUBITS)
    print(f"   Energía exacta de referencia: {exact_energy:.6f}")

    # --- PASO 3: CONFIGURAR Y ENVIAR TRABAJO A HARDWARE ---
    print(f"\n--- PASO 3: EJECUTANDO TRABAJO EN '{BACKEND_NAME}' ---")
    try:
        # Nos conectamos al hardware real.
        backend = service.backend(BACKEND_NAME)
        print(f"   Transpilando circuito para '{backend.name}'...")
        # Transpilamos el circuito para adaptarlo a las compuertas nativas y la topología del hardware.
        isa_circuit = transpile(qpe_circuit, backend=backend, optimization_level=3)
        
        print(f"   Enviando trabajo con {SHOTS} shots...")
        # Usamos la primitiva Sampler para ejecutar el circuito.
        sampler = Sampler(mode=backend)
        # El método run envía el trabajo al hardware de IBM.
        job = sampler.run([isa_circuit], shots=SHOTS)
        print(f"   ✅ Trabajo enviado exitosamente. ID: {job.job_id()}")
    except Exception as e:
        # Manejo de errores en caso de fallo al enviar el trabajo.
        print(f"   ❌ Error al configurar o enviar el trabajo. Error: {e}")
        return

    # --- PASO 4: ESPERAR Y RECUPERAR RESULTADOS ---
    print("\n--- PASO 4: ESPERANDO RESULTADOS DEL HARDWARE ---")
    print("   (Esto puede tardar varios minutos. Puedes monitorear el trabajo en IBM Quantum)")
    # El método .result() espera a que el trabajo termine y devuelve los resultados.
    result = job.result()
        
    # Se accede a los conteos de medición a través del registro clásico.
    counts = result[0].data.c.get_counts()
        
    print("   ✅ ¡Trabajo completado y resultados recibidos!")

    # Se guarda una copia de los conteos crudos en un archivo JSON para futura referencia.
    json_path = os.path.join(output_dir, f"results_real_{job.job_id()}.json")
    with open(json_path, "w") as f:
        json.dump(counts, f, indent=2)
    print(f"   Resultados crudos guardados en: {json_path}")

    # --- PASO 5: ANALIZAR RESULTADOS ---
    print("\n--- PASO 5: ANALIZANDO RESULTADOS ---")
    # Llamamos a nuestra función de análisis con los datos obtenidos.
    analyze_real_results(
        counts=counts,
        exact_energy=exact_energy,
        qpe_qubits=QPE_QUBITS,
        t_evolution=ising_model.t_evolution
    )

    # --- PASO 6: VISUALIZAR RESULTADOS ---
    print("\n--- PASO 6: GENERANDO HISTOGRAMA FINAL ---")
    # Se crea un histograma visual a partir de los conteos.
    fig = plot_histogram(
        counts,
        number_to_keep=15, # Se muestran más barras debido al ruido del hardware.
        sort='value_desc',
        title=f"Resultados de Hardware Real: '{backend.name}'"
    )
    # Se guarda la figura en la carpeta de resultados.
    hist_path = os.path.join(output_dir, f"Histograma_real_{job.job_id()}.png")
    fig.savefig(hist_path)
    print(f"   ✅ Histograma guardado en: {hist_path}")

# --- PUNTO DE ENTRADA DEL SCRIPT ---
# Se asegura de que la función principal se ejecute cuando el script sea llamado directamente.
if __name__ == '__main__':
    main()