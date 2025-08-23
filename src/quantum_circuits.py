# src/quantum_circuits.py

from qiskit import QuantumCircuit
from qiskit.circuit.library import TwoLocal
import numpy as np

def create_vqe_ansatz(n_qubits: int, repetitions: int = 1) -> QuantumCircuit:
    """
    Crea un circuito cuántico parametrizado (ansatz) para el VQE.

    Este ansatz 'TwoLocal' es un diseño estándar y eficiente que alterna
    capas de rotaciones de un solo qubit (las 'perillas' que podemos girar)
    y capas de entrelazamiento (que crean correlaciones cuánticas).

    Args:
        n_qubits (int): El número de qubits (igual al número de espines).
        repetitions (int): El número de veces que se repiten las capas de 
                           rotación y entrelazamiento. Más repeticiones 
                           permiten estados más complejos.

    Returns:
        QuantumCircuit: El circuito cuántico parametrizado listo para ser usado.
    """
    # 'ry' son rotaciones en el eje Y (buenas para estados reales)
    # 'cz' es la puerta de entrelazamiento Control-Z
    ansatz = TwoLocal(
        num_qubits=n_qubits,
        rotation_blocks='ry',
        entanglement_blocks='cz',
        entanglement='linear', # Entrelaza qubits vecinos: 0-1, 1-2, etc.
        reps=repetitions
    )
    
    return ansatz

# --- Punto de entrada para ejecución directa (para pruebas) ---
if __name__ == '__main__':
    # Importamos matplotlib para poder mostrar el gráfico
    import matplotlib.pyplot as plt

    # Parámetros para una prueba visual
    N_QUBITS = 2
    REPS = 1

    # Creamos el ansatz
    my_ansatz = create_vqe_ansatz(n_qubits=N_QUBITS, repetitions=REPS)

    # Imprimimos el circuito para visualizarlo
    print(f"Ansatz para {N_QUBITS} qubits con {REPS} repetición(es):")
    
    # Usamos el visualizador 'mpl' y mostramos la figura
    my_ansatz.draw('mpl')
    plt.show()

    # Mostramos cuántos parámetros (perillas) tiene nuestro circuito
    num_params = my_ansatz.num_parameters
    print(f"\nNúmero de parámetros ajustables: {num_params}")