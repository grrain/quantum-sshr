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
# qc.cx(0,2)
qc.ccx(1,2,3)  # 控制位 q[0], q[1], q[2], 目标位 q[3]
# qc.cx(0,2)
qc.cx(0,1)


# qc.ccx(1,2,3)  # 控制位 q[0], q[1], q[2], 目标位 q[3]
qc.cx(0,3)


# qc.cx(1,3)
# qc.cx(2,3)

# qc.cx(2,3)
print(qc)
tt = qc_to_truth_table(qc,n)
print(tt)
n1 = int(tt[::], 2)
n2 = int(tt[::-1], 2)
print(n1)
print(n2)
# n = 7
# check_number = 50
# for i in range(check_number):
#     print(f'test{i}:-------------------------------')
#     s1 = generate_random_binary_string(n)
#     # s1 = '00001101111011001010100101101100'
#     # print(s1)

#     start = time.perf_counter()  # 高精度计时器
#     qc = greedy_alg(s1,n)
#     end = time.perf_counter()
#     print(f"函数执行耗时: {end - start:.6f} 秒")
#     qc_cost = get_qc_cost(qc,n)
#     qc_cost.append(f'{end - start:.6f}')
#     print(f'qc2_cost:\n{qc_cost}')
#     print(f'qc2:\n{qc}')
#     tt = qc_to_truth_table(qc,n)
#     if(tt != s1):
#         print(qc)
#         if(tt!=s1):
#             print(tt)
#             print(s1)
#         assert (tt == s1)
        
# print("ALL ACCESS!")