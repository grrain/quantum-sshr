import copy
import sys
sys.path.append('../')
import q_lib
from q_lib.package.functional import *

from qiskit import QuantumCircuit
from qiskit.circuit import Gate, Instruction
from qiskit.converters import circuit_to_dag, dag_to_circuit

from qiskit import QuantumCircuit
from qiskit.converters import circuit_to_dag, dag_to_circuit


from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, CXGate

from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, CXGate
from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, CXGate

def is_qubit_modified(inst, qubit):
    """判断某个指令是否修改了指定 qubit"""
    return qubit in inst.qubits and not isinstance(inst.operation, CXGate)

from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, CXGate

def optimize_cnot_x_by_qubit(circuit: QuantumCircuit) -> QuantumCircuit:
    instructions = list(circuit.data)
    to_remove = set()

    for q in range(circuit.num_qubits):
        ops_on_q = [(i, inst) for i, inst in enumerate(instructions) if circuit.qubits[q] in inst.qubits]
        
        # 遍历这个 qubit 上的操作序列
        for i in range(len(ops_on_q) - 2):
            idx1, inst1 = ops_on_q[i]
            idx2, inst2 = ops_on_q[i + 1]
            idx3, inst3 = ops_on_q[i + 2]

            # 必须是 X - CX - X 且 q 是 target（即在 CX 中排第二个）
            if (isinstance(inst1.operation, XGate) and
                isinstance(inst2.operation, CXGate) and
                isinstance(inst3.operation, XGate) and
                inst2.qubits[1] == circuit.qubits[q] and
                inst1.qubits[0] == circuit.qubits[q] and
                inst3.qubits[0] == circuit.qubits[q]):
                
                to_remove.update({idx1, idx3})
                break  # 只消除一对 X，避免多次跳跃匹配造成偏移

    # 构建新电路
    new_circuit = QuantumCircuit(circuit.num_qubits)
    for i, inst in enumerate(instructions):
        if i not in to_remove:
            new_circuit.append(inst.operation, inst.qubits, inst.clbits)

    return new_circuit

def optimize_until_fixed(circuit: QuantumCircuit) -> QuantumCircuit:
    prev = None
    current = circuit
    while prev != current:
        prev = current
        current = optimize_cnot_x_by_qubit(current)
    return current




qc = synthesize_hypercube([2,3,5],3)
qc = optimize_adjacent_x(qc)
print(qc)
qc = optimize_until_fixed(qc)
print(qc)