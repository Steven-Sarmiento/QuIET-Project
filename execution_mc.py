# =================================================================
# execution_mc.py (Versión Optimizada)
# Simulación del Modelo de Ising Clásico usando Monte Carlo para
# visualizar el contraste entre un régimen ordenado (baja T) y
# uno desordenado (alta T).
# =================================================================

# --- 1. LIBRERÍAS ---
from src.ising_system import IsingSystem
import matplotlib.pyplot as plt

# --- 2. SCRIPT PRINCIPAL ---
def main():
    """Flujo de ejecución principal del script."""
    # --- PARÁMETROS DE LA SIMULACIÓN ---
    # Nota: N_SPINS es grande para observar el comportamiento colectivo.
    N_SPINS = 500
    J_COUPLING = 1.0  # Positivo para ferromagnetismo (los espines tienden a alinearse).
    G_FIELD = 0.0     # El campo transversal no se usa en este modelo clásico.
    MC_STEPS = 50000  # Número de pasos para que el sistema alcance el equilibrio.
    
    # Se eligen dos temperaturas para mostrar la transición de fase.
    TEMP_LOW = 0.5    # Debajo de la temperatura crítica: se espera orden.
    TEMP_HIGH = 3.0   # Por encima de la temperatura crítica: se espera desorden.

    # --- PASO 1: INICIALIZACIÓN DEL SISTEMA ---
    print("--- PASO 1: INICIALIZANDO EL SISTEMA DE ISING ---")
    # Se crea una única instancia del modelo que se usará para ambas simulaciones.
    ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)

    # --- PASO 2: EJECUCIÓN DE LAS SIMULACIONES ---
    print(f"\n--- PASO 2: EJECUTANDO SIMULACIONES MONTE CARLO ---")
    print(f"   Simulando a T={TEMP_LOW} (Baja)...")
    results_low_temp = ising_model.solve_monte_carlo(steps=MC_STEPS, temperature=TEMP_LOW)
    
    print(f"   Simulando a T={TEMP_HIGH} (Alta)...")
    results_high_temp = ising_model.solve_monte_carlo(steps=MC_STEPS, temperature=TEMP_HIGH)
    print("✅ Simulaciones completadas.")

    # --- PASO 3: VISUALIZACIÓN DE RESULTADOS ---
    print("\n--- PASO 3: GENERANDO GRÁFICOS ---")
    # Se usa un estilo visualmente más agradable para los gráficos.
    plt.style.use('seaborn-v0_8-whitegrid')
    fig, (ax1, ax2) = plt.subplots(
        nrows=2, 
        ncols=1, 
        figsize=(12, 10), 
        sharex=True # Comparten el mismo eje X para una comparación fácil.
    )
    fig.suptitle('Simulación de Monte Carlo del Modelo de Ising', fontsize=16)

    # Gráfico para baja temperatura
    ax1.plot(results_low_temp['step'], results_low_temp['magnetization'], color='royalblue')
    ax1.set_title(f'Régimen Ordenado (Ferromagnético) a Temperatura Baja (T={TEMP_LOW})')
    ax1.set_ylabel('Magnetización Total')
    # Se define un límite claro para la magnetización.
    ax1.set_ylim(-N_SPINS - 5, N_SPINS + 5)

    # Gráfico para alta temperatura
    ax2.plot(results_high_temp['step'], results_high_temp['magnetization'], color='crimson')
    ax2.set_title(f'Régimen Desordenado (Paramagnético) a Temperatura Alta (T={TEMP_HIGH})')
    ax2.set_xlabel('Paso de Monte Carlo')
    ax2.set_ylabel('Magnetización Total')
    ax2.set_ylim(-N_SPINS - 5, N_SPINS + 5)

    plt.tight_layout(rect=[0, 0, 1, 0.96]) # Ajuste para que el título no se superponga
    print("✅ Gráfico listo. Mostrando ventana...")
    plt.show()

# --- PUNTO DE ENTRADA DEL SCRIPT ---
if __name__ == '__main__':
    main()