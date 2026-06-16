import copy
import sys
sys.path.append('../')
import q_lib
from q_lib.package.functional import *


###  新函数
from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, CXGate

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










def bitcount(n):
    return bin(n).count('1')

def find_valid_k_sets_dfs(nums, k):
    result = []
    n = len(nums)

    def dfs(a1, index, path, used_mask, depth):
        if len(path) == k - 1:
            xor_sum = 0
            total_bits = 0
            for b in path:
                xor_sum ^= b
                total_bits += bitcount(b)
            if bitcount(xor_sum) == total_bits:
                combo = [a1] + [a1 ^ b for b in path]
                result.append(combo)
            return

        for i in range(index, n):
            ai = nums[i]
            bi = ai ^ a1
            if used_mask & bi:
                continue  # bit 位冲突，剪枝
            dfs(a1, i + 1, path + [bi], used_mask | bi, depth + 1)

    for i in range(n):
        a1 = nums[i]
        dfs(a1, i + 1, [], 0, 1)

    return result

def generate_parallel(minterms:list): #minterms变为basis，根据minterms生成对应的parallel
    k = len(minterms) - 1
    basis = copy.deepcopy(minterms)
    origin,in_set ,not_in_set = basis[0], list(basis), []
    transformation = [elem^origin for elem in basis[1:]] # 变换后的基
    def check_bitwise_and_not_one(transformation):# 基的与 为1，说明不构成基
        for a, b in combinations(transformation, 2):
            if (a & b):
                return False
        return True
    if check_bitwise_and_not_one(transformation) != True: return None
    for add_time in range(2,k+1):
        for combo in combinations(transformation,add_time):
            cur = sum(combo) ^ origin # 这个应该是向量求和，这个sum 还有待商榷 应该异或并且没有2=1+1出现
            if cur in minterms:in_set.append(cur)
            else:not_in_set.append(cur)

    ret = basis
    ret.extend(not_in_set)
    return ret



t_cost = [0,0,7,16,24,32,40,48,56]
h_cost = [0,0,2,6,20,28,36,44,42]
sigle_gate_cost = [1,0,9,22,44,60,76,92,108]
cnot_cost = [0,1,6,14,10,14,18,22,26]
ancillary_cost = [0,0,0,1,1,2,2,3,3]

# 示例
num_vars = 8



filename = f'new={num_vars}_all_parallel.txt'
with open(filename, 'w') as file:
    nums = [_ for _ in range(2**num_vars)]
    total_number = 0
    for i in range(num_vars+1):
        k = i + 1
        parallelotope = find_valid_k_sets_dfs(nums, k)
        total_number += len(parallelotope)
        for p in parallelotope:
            # 合成p的电路，p中是起点和基向量
            qc = synthesize_hypercube(p,num_vars)
            qc = optimize_adjacent_x(qc)
            qc = optimize_until_fixed(qc)
            # 计算电路花费
            qc_cost = get_qc_cost(qc,num_vars)
            t_num = sum([a * b for a, b in zip_longest(qc_cost, t_cost, fillvalue=0)])
            h_num = sum([a * b for a, b in zip_longest(qc_cost, h_cost, fillvalue=0)])
            sigle_gate_num = sum([a * b for a, b in zip_longest(qc_cost, sigle_gate_cost, fillvalue=0)])
            cnot_num = sum([a * b for a, b in zip_longest(qc_cost, cnot_cost, fillvalue=0)])
            ancillary_num = sum([a * b for a, b in zip_longest(qc_cost, ancillary_cost, fillvalue=0)])
            file.write(','.join(map(str, generate_parallel(p))) + f' {t_num} {str(sigle_gate_num)} {str(cnot_num)} {str(ancillary_num)}\n')


print(total_number)
