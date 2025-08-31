# QuIET-Project: Quantum Ising Energy Testbed 
[![Estado del Proyecto: Completado](https://img.shields.io/badge/estado-completado-green.svg)](https://gitlab.com/Quantum-Mechanics-Projects/QuIET-Project)
[![Licencia: MIT](https://img.shields.io/badge/Licencia-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Un banco de pruebas para calcular la energía del estado fundamental del Modelo de Ising Transversal utilizando el algoritmo de Estimación de Fase Cuántica (QPE) en simuladores y hardware cuántico real de IBM.

## 📝 Descripción del Proyecto

Este proyecto explora uno de los problemas fundamentales en la física cuántica: encontrar la energía del estado fundamental de un sistema. Se utiliza el **Modelo de Ising Transversal 1D**, un modelo canónico en el estudio del magnetismo cuántico, como sistema de prueba.

El objetivo principal es implementar y evaluar el algoritmo de **Estimación de Fase Cuántica (QPE)** para calcular esta energía bajo tres condiciones distintas:
1.  **Simulación Ideal:** Una ejecución en un simulador perfecto sin ruido, que sirve como benchmark teórico.
2.  **Simulación con Ruido:** Una simulación que incorpora un modelo de ruido calibrado a partir de un computador cuántico real de IBM (`ibm_brisbane`) para predecir el impacto de los errores del hardware.
3.  **Ejecución en Hardware Real:** El envío del experimento a un dispositivo cuántico real de IBM para obtener resultados del mundo físico.

El proyecto compara cuantitativamente los resultados de estos tres escenarios para analizar el efecto del **error de precisión** (debido a un número finito de qubits) y el **error de ruido** del hardware.

---

## 📂 Estructura del Proyecto

El repositorio está organizado de la siguiente manera:
-   `src/ising_system.py`: Clase principal que encapsula la física del Modelo de Ising y la construcción del circuito QPE.
-   `execution_qpe.py`: Script para ejecutar la simulación **ideal** (sin ruido).
-   `execution_noisy_qpe.py`: Script para ejecutar la simulación **con un modelo de ruido**.
-   `execution_real_qpe.py`: Script para enviar y ejecutar el experimento en **hardware real** de IBM.
-   `compare_results.py`: Herramienta de análisis para comparar los resultados de los tres experimentos anteriores.
-   `results/`: Carpeta donde se guardan todos los gráficos y resultados generados.
-   `papers/`: Carpeta donde se encuentra el PDF con el artículo completo.
-   `docs/`: Carpeta con documentación adicional, incluyendo `methodology.md`.

---

## ⚙️ Instalación y Configuración

Para poner en marcha este proyecto en tu entorno local, sigue estos pasos:

1.  **Clonar el repositorio:**
    ```bash
    git clone https://gitlab.com/Quantum-Mechanics-Projects/QuIET-Project.git
    cd QuIET-Project
    ```

2.  **Crear y activar un entorno virtual:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

3.  **Instalar las dependencias:**
    Este proyecto requiere las siguientes librerías. Puedes instalarlas con pip:
    ```bash
    pip install qiskit qiskit-ibm-runtime qiskit-aer numpy matplotlib pandas scipy
    ```

4.  **Configurar credenciales de IBM Quantum:**
    Para ejecutar en hardware real, necesitas una cuenta de IBM Quantum. Guarda tu token de API y la primera vez que ejecutes el script `execution_real_qpe.py`, Qiskit te pedirá que lo introduzcas para guardarlo localmente.

---

## 🚀 Uso de los Scripts

Cada script principal se puede ejecutar directamente desde la terminal. Asegúrate de tener tu entorno virtual activado.

### 1. Simulación Ideal (Benchmark)

Este script ejecuta el QPE en un simulador perfecto. Es útil para analizar el **error de precisión** del algoritmo.

```bash
python execution_qpe.py
```

### 2. Simulación con Ruido

Este script utiliza un modelo de ruido calibrado del backend ibm_brisbane.

```bash
python execution_noisy_qpe.py
```
### 3. Ejecución en Hardware Real

Este script envía el experimento al hardware real de IBM. Requiere conexión a IBM Quantum y configuración de token.

```bash
python execution_real_qpe.py
```
### 4. Comparación de Resultados

Este script genera gráficos comparativos entre simulación ideal, simulación con ruido y hardware real.

```bash
python compare_results.py
```


📚 Cómo citar este proyecto

Si deseas referenciar el QuIET-Project en tu trabajo, usa la siguiente referencia:


@misc{Sarmiento2025QuIET,
  author       = {Sarmiento Arboleda, Jorge Steven},
  title        = {{QuIET-Project: A Testbed for Distinguishing Algorithmic and Physical Error in Quantum Phase Estimation}},
  year         = {2025},
  publisher    = {GitLab},
  journal      = {GitLab repository},
  howpublished = {\url{[https://gitlab.com/Quantum-Mechanics-Projects/QuIET-Project](https://gitlab.com/Quantum-Mechanics-Projects/QuIET-Project)}}
}

🔖 Licencia

Este proyecto está bajo la licencia MIT. Consulta el archivo LICENSE para más detalles.

📌 Estado del Proyecto

Desarrollo completo.

Código revisado y funcional para simulación ideal, ruidosa y hardware real.

Informe y artículo finalizado en papers/QuIET-Project_Article.pdf.