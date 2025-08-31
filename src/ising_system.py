# ============================================================
# src/ising_system.py
#
# Clase que encapsula la física del Modelo de Ising Transversal.
# Contiene métodos para:
# 1. Construir el Hamiltoniano del sistema.
# 2. Resolverlo de forma clásica para obtener la energía exacta.
# 3. Simularlo con Monte Carlo clásico (aunque no se usa en este proyecto).
# 4. Construir el circuito cuántico para el algoritmo QPE.
# ============================================================

# --- 1. LIBRERÍAS ---
import numpy as np
import pandas as pd
import random
from scipy.linalg import expm
from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister
from qiskit.circuit.library import QFT, UnitaryGate

# --- 2. CLASE PRINCIPAL: IsingSystem ---
class IsingSystem:
    """
    Modela un sistema de N espines con interacciones de Ising y un campo transversal.
    """
    def __init__(self, n_spins: int, j: float, g: float):
        """
        Inicializa el sistema con sus parámetros físicos.

        Args:
            n_spins (int): Número de espines en el sistema (qubits).
            j (float): Constante de acoplamiento de espines.
            g (float): Fuerza del campo magnético transversal.
        """
        self.n_spins = n_spins
        self.j = j
        self.g = g
        # Se construye la matriz del Hamiltoniano al inicializar la clase.
        self.hamiltonian_matrix = self._create_hamiltonian()
        self.t_evolution = None  # Se usará para almacenar el tiempo de evolución 't' del QPE.
        print(f"✅ Sistema Ising de {n_spins} espines inicializado (J={j}, g={g}).")

    def _create_hamiltonian(self) -> np.ndarray:
        """
        Construye la matriz del Hamiltoniano del Modelo de Ising usando productos tensoriales.
        
        La ecuación del Hamiltoniano es: H = -J * sum(Z_i Z_{i+1}) - g * sum(X_i).
        """
        # Definición de las matrices de Pauli (X y Z) y la matriz identidad.
        pauli_x = np.array([[0, 1], [1, 0]])
        pauli_z = np.array([[1, 0], [0, -1]])
        identity = np.identity(2)
        dim = 2**self.n_spins

        # Término de interacción (ZZ)
        interaction_term = np.zeros((dim, dim))
        for i in range(self.n_spins - 1):
            op_list = [identity] * self.n_spins
            op_list[i] = pauli_z
            op_list[i+1] = pauli_z
            # Se construye el producto tensorial para el término de interacción ZZ.
            op = op_list[0]
            for o in op_list[1:]:
                op = np.kron(op, o)
            interaction_term += op

        # Término de campo magnético (X)
        field_term = np.zeros((dim, dim))
        for i in range(self.n_spins):
            op_list = [identity] * self.n_spins
            op_list[i] = pauli_x
            # Se construye el producto tensorial para el término de campo X.
            op = op_list[0]
            for o in op_list[1:]:
                op = np.kron(op, o)
            field_term += op
        
        # Se ensambla el Hamiltoniano completo.
        return -self.j * interaction_term - self.g * field_term

    def solve_exact(self) -> float:
        """
        Calcula la energía del estado fundamental (ground state), que es el autovalor mínimo
        del Hamiltoniano.
        
        Utiliza `np.linalg.eigvalsh` para matrices hermitianas, lo cual es más eficiente.
        """
        return np.min(np.linalg.eigvalsh(self.hamiltonian_matrix))

    def solve_monte_carlo(self, steps: int, temperature: float) -> pd.DataFrame:
        """
        Simula el sistema usando el algoritmo de Monte Carlo de Metropolis.
        
        Esta función no se utiliza en el contexto de tu proyecto de QPE, pero
        se incluye para mostrar un método de simulación clásico alternativo.
        """
        config = np.random.choice([-1, 1], size=self.n_spins)
        history = []
        for step in range(steps):
            s = random.randint(0, self.n_spins - 1)
            # Condiciones de contorno periódicas.
            l = config[s - 1]
            r = config[(s + 1) % self.n_spins]
            dE = 2 * self.j * config[s] * (l + r)
            if dE < 0 or random.random() < np.exp(-dE / temperature):
                config[s] *= -1
            history.append({'step': step, 'magnetization': np.sum(config)})
        return pd.DataFrame(history)

    def build_qpe_circuit(self, num_evaluation_qubits: int):
        """
        Construye el circuito cuántico para el algoritmo de Estimación de Fase (QPE).
        """
        # Se establece un tiempo de evolución FIJO de t = 1.0. Esto es una elección
        # de diseño que impacta directamente en la resolución del algoritmo.
        t = 1.0
        self.t_evolution = t
        print(f"⏱  Tiempo de evolución fijo establecido: t = {t:.4f}")

        # --- Definición de los registros cuántico y clásico ---
        # Se crean los registros para los qubits de evaluación (ancillas) y el sistema físico.
        qreg_eval = QuantumRegister(num_evaluation_qubits, name="eval")
        qreg_sys = QuantumRegister(self.n_spins, name="sys")
        creg = ClassicalRegister(num_evaluation_qubits, name="c")
        qpe_circuit = QuantumCircuit(qreg_eval, qreg_sys, creg)
        
        # --- Preparación de estados ---
        # 1. Aplicación de Hadamard en los qubits de evaluación para crear una superposición.
        qpe_circuit.h(qreg_eval)
        
        # 2. Preparación del estado inicial del sistema con una superposición simple.
        qpe_circuit.h(qreg_sys)
        
        # --- Aplicación de las unitarias controladas ---
        # Se aplica el operador de evolución U^(2^j) controlado por cada qubit de evaluación.
        for j in range(num_evaluation_qubits):
            power = 2**j
            # Se calcula la matriz unitaria U = exp(-iHt).
            unitary_matrix = expm(-1j * self.hamiltonian_matrix * t * power)
            # Se crea una compuerta controlada a partir de la matriz.
            controlled_gate = UnitaryGate(unitary_matrix, label=f"U^{power}").control(1)
            # Se añade la compuerta al circuito.
            qpe_circuit.append(controlled_gate, [qreg_eval[j]] + qreg_sys[:])
        
        # --- Transformada de Fourier Cuántica Inversa (IQFT) ---
        # Aplica la IQFT al registro de evaluación para extraer la fase.
        qpe_circuit.append(QFT(num_evaluation_qubits, inverse=True), qreg_eval)
        
        # --- Medición ---
        # Mide los qubits de evaluación y guarda los resultados en el registro clásico.
        qpe_circuit.measure(qreg_eval, creg)
        
        print(f"✅ Circuito QPE construido: {qpe_circuit.num_qubits} qubits, {qpe_circuit.depth()} de profundidad.")
        return qpe_circuit