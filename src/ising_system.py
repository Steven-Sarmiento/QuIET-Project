# ============================================================
# src/ising_system.py (Final Corrected Version)
# ============================================================

# --- 1. LIBRERÍAS ---
import numpy as np
import pandas as pd
import random
from scipy.linalg import expm
# --- CAMBIO AQUÍ: Importamos QuantumRegister ---
from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister
from qiskit.quantum_info import Operator
from qiskit.circuit.library import QFT, UnitaryGate

# --- 2. CLASE PRINCIPAL: IsingSystem ---
class IsingSystem:
    # (El resto de la clase: __init__, _create_hamiltonian, etc. no cambia)
    def __init__(self, n_spins: int, j: float, g: float):
        self.n_spins = n_spins; self.j = j; self.g = g
        self.hamiltonian_matrix = None; self.t_evolution = None
        print(f"✅ Sistema Ising de {n_spins} espines inicializado (J={j}, g={g}).")
    def _create_hamiltonian(self) -> np.ndarray:
        pauli_x=np.array([[0,1],[1,0]]); pauli_z=np.array([[1,0],[0,-1]]); identity=np.identity(2)
        dim=2**self.n_spins; interaction_term=np.zeros((dim,dim)); field_term=np.zeros((dim,dim))
        for i in range(self.n_spins-1):
            op_list=[identity]*self.n_spins; op_list[i]=pauli_z; op_list[i+1]=pauli_z
            op=op_list[0]
            for o in op_list[1:]: op=np.kron(op,o)
            interaction_term+=op
        for i in range(self.n_spins):
            op_list=[identity]*self.n_spins; op_list[i]=pauli_x
            op=op_list[0]
            for o in op_list[1:]: op=np.kron(op,o)
            field_term+=op
        return -self.j*interaction_term - self.g*field_term
    def solve_exact(self) -> float:
        if self.hamiltonian_matrix is None: self.hamiltonian_matrix=self._create_hamiltonian()
        return np.min(np.linalg.eigvalsh(self.hamiltonian_matrix))
    def solve_monte_carlo(self, steps: int, temperature: float) -> pd.DataFrame:
        config = np.random.choice([-1, 1], size=self.n_spins); history = []
        for step in range(steps):
            s=random.randint(0, self.n_spins-1); l=config[s-1]; r=config[(s+1)%self.n_spins]
            dE=2*self.j*config[s]*(l+r)
            if dE<0 or random.random()<np.exp(-dE/temperature): config[s]*=-1
            history.append({'step':step, 'magnetization':np.sum(config)})
        return pd.DataFrame(history)

    # --- 4. SOLUCIÓN CUÁNTICA: CIRCUITO DE ESTIMACIÓN DE FASE (QPE) ---
    def build_qpe_circuit(self, num_evaluation_qubits: int):
        if self.hamiltonian_matrix is None:
            self.hamiltonian_matrix = self._create_hamiltonian()

        eigenvalues = np.linalg.eigvalsh(self.hamiltonian_matrix)
        energy_range = np.max(eigenvalues) - np.min(eigenvalues)
        t = (2 * np.pi / energy_range) if energy_range > 1e-6 else 1.0
        self.t_evolution = t
        print(f"⏱  Tiempo de evolución dinámico calculado: t = {t:.4f}")

        # --- LÍNEAS CORREGIDAS ---
        # 1. Crear explícitamente tanto el registro cuántico como el clásico.
        qreg = QuantumRegister(num_evaluation_qubits + self.n_spins, name="q")
        creg = ClassicalRegister(num_evaluation_qubits, name="c")
        # 2. Pasar los OBJETOS de registro al constructor del circuito.
        qpe_circuit = QuantumCircuit(qreg, creg)
        
        # --- El resto del método no cambia ---
        system_qubits_reg = range(num_evaluation_qubits, qreg.size)
        
        qpe_circuit.h(range(num_evaluation_qubits))
        
        if self.n_spins == 2:
            qpe_circuit.h(system_qubits_reg)
            qpe_circuit.ry(0.3, system_qubits_reg[0])
            qpe_circuit.ry(0.3, system_qubits_reg[1])
        else:
            qpe_circuit.h(system_qubits_reg)

        for j in range(num_evaluation_qubits):
            power = 2**j
            unitary_matrix = expm(-1j * self.hamiltonian_matrix * t * power)
            controlled_gate = UnitaryGate(unitary_matrix).control(1)
            qpe_circuit.append(controlled_gate, [qreg[j]] + [qreg[k] for k in system_qubits_reg])
        
        qpe_circuit.append(QFT(num_evaluation_qubits, inverse=True), range(num_evaluation_qubits))
        
        qpe_circuit.measure(range(num_evaluation_qubits), creg)
        
        print(f"✅ Circuito QPE construido: {qpe_circuit.num_qubits} qubits, {qpe_circuit.depth()} de profundidad.")
        return qpe_circuit