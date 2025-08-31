# Methodology

### Modelo Físico
El sistema estudiado es el **Modelo de Ising Transversal** con $N=2$ espines, un banco de pruebas estándar para algoritmos cuánticos `\cite{Feniou2025, Mohtashim2025}`. El Hamiltoniano se define como:
$$H = -J \sum_{i=0}^{1} \sigma_z^{(i)} \sigma_z^{(i+1)} - g \sum_{i=0}^{1} \sigma_x^{(i)}$$
Los parámetros se fijaron en $J=0.9$ y $g=1.3$, resultando en una energía del estado fundamental de $E_0 = -2.751363$.

### Algoritmo y Configuración
Se utilizó el algoritmo de **Estimación de Fase Cuántica (QPE)** para calcular la energía del sistema. La implementación se realizó con **Qiskit**, usando 4 qubits de evaluación, lo que introduce un **error de cuantización** inherente `\cite{Nielsen2010, kandala2017hardware}`.

Se compararon tres escenarios con 8192 shots cada uno:
1.  **Simulación Ideal** (sin ruido).
2.  **Simulación Ruidosa** (con el modelo de ruido de `ibm_brisbane`).
3.  **Hardware Real** (ejecución en `ibm_brisbane`).

### Análisis de Resultados
El análisis contrastó el valor numérico de la energía estimada con la distribución estadística de los resultados. Se observó que, si bien el error numérico fue consistentemente bajo ($\approx 0.09\%$) en los tres casos, la certeza estadística se degradó drásticamente por el ruido, transformando un resultado de alta probabilidad en una distribución casi aleatoria en el hardware real.