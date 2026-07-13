from package.functional import f1, get_qc_cost,qc_to_truth_table,generate_random_binary_string,string2list,optimize_adjacent_x
from qiskit.transpiler.passes import Optimize1qGates,BasisTranslator
from qiskit import QuantumCircuit
from qiskit.circuit import Qubit
import time
from qiskit.circuit.equivalence_library import StandardEquivalenceLibrary as std_eqlib
from qiskit.transpiler import PassManager
from qiskit.converters import circuit_to_dag


n = 3
qc = QuantumCircuit(n+1)

qc.cx(0,1)
qc.ccx(1,2,3)
qc.cx(0,1)


qc.cx(0,3)

print(qc)
tt = qc_to_truth_table(qc,n)
print(tt)
n1 = int(tt[::], 2)
n2 = int(tt[::-1], 2)
print(n1)
print(n2)