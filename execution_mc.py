# execution_mc.py

from src.ising_system import IsingSystem
import matplotlib.pyplot as plt

# --- PARÁMETROS ---
N_SPINS = 50
J_COUPLING = 1.0
G_FIELD = 1.0
MC_STEPS = 10000
TEMP_LOW = 0.5
TEMP_HIGH = 3.0

# --- EJECUCIÓN ---
ising_model = IsingSystem(n_spins=N_SPINS, j=J_COUPLING, g=G_FIELD)

print(f"\n--- Corriendo simulación a T={TEMP_LOW} (Baja) ---")
results_low_temp = ising_model.solve_monte_carlo(steps=MC_STEPS, temperature=TEMP_LOW)

print(f"\n--- Corriendo simulación a T={TEMP_HIGH} (Alta) ---")
results_high_temp = ising_model.solve_monte_carlo(steps=MC_STEPS, temperature=TEMP_HIGH)

# --- GRÁFICOS ---
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10))

ax1.plot(results_low_temp['step'], results_low_temp['magnetization'])
ax1.set_title(f'Comportamiento Ordenado a T={TEMP_LOW}')
ax1.set_ylabel('Magnetización Total')
ax1.grid(True)

ax2.plot(results_high_temp['step'], results_high_temp['magnetization'], color='r')
ax2.set_title(f'Comportamiento Desordenado a T={TEMP_HIGH}')
ax2.set_xlabel('Paso de Monte Carlo')
ax2.set_ylabel('Magnetización Total')
ax2.grid(True)

plt.subplots_adjust(hspace=0.4) 
plt.show()