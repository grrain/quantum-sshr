from itertools import combinations, zip_longest
import qiskit
from qiskit.circuit import Qubit
from qiskit_aer import Aer,AerSimulator
from qiskit.visualization import plot_histogram
from qiskit.circuit.library import MCXGate,XGate
import random
import math
from .optimal_functions import *

def int_to_binary(number: int, length:int) -> str:
    binary_str = format(number, 'b')
    if len(binary_str) < length:
        binary_str = '0' * (length - len(binary_str)) + binary_str
    return binary_str

def group_by_bit_positions(numbers,numvars):
    numbers = [int_to_binary(number,numvars) for number in numbers]
    result = []
    for index, number in enumerate(numbers):
        cur = []
        for bit_position, bit in enumerate(number):
            if bit == '1':
                flag = True
                for pre in result:
                    if bit_position in pre:
                        flag = False
                if flag:
                    cur.append(bit_position)
        if cur != []:
            result.append(cur)
    return result

def string2list(truth_table:str):
        index_list = []
        for i, bit in enumerate(reversed(truth_table)):
            if bit == '1':
                index_list.append(i)
        return index_list

def list2string(index_list:list,dimension:int):
    n = 2**dimension
    binary_string = ['0'] * n
    for index in index_list:
        if 0 <= index < n:
            binary_string[n - 1 - index] = '1'
    return ''.join(binary_string)

def add_lists_inplace(list1, list2):
    if len(list1) != len(list2):
        raise ValueError("The lengths of the two lists are different.")
    for i in range(len(list1)):
        list1[i] += list2[i]


def find_identical_bits(numbers:list,dimension:int)->tuple:
    if not numbers:
        return []
    max_length = dimension
    identical_bits,signal = [], []
    for k in range(max_length):
        first_bit = (numbers[0] >> k) & 1
        all_identical = True

        for number in numbers:
            if ((number >> k) & 1) != first_bit:
                all_identical = False
                break

        if all_identical:
            identical_bits.append(k)
            signal.append((numbers[0] >> k) & 1)
    identical_bits = [dimension-1-i for i in identical_bits]
    return identical_bits[::-1],signal[::-1]


def qc_to_truth_table(qc:"QuantumCircuit",numvars:int):
    tt = ''
    def create_circuit_with_x_gates(n):
        ret_list = []
        num_qubits = n + 1

        for i in range(2**n):
            qc = QuantumCircuit(num_qubits,1)
            binary_repr = format(i, f'0{n}b')
            for j in range(n):
                if binary_repr[j] == '1':
                    qc.x(j)
            ret_list.append(qc)

        return ret_list
    qc_list = create_circuit_with_x_gates(numvars)
    
    for qc_base in qc_list:
        qc_combined = qc_base.compose(qc)
        qc_combined.measure([numvars],[0])

        simulator = Aer.get_backend('qasm_simulator')
        sim_result = simulator.run(qc_combined,shots=1).result()
        counts = sim_result.get_counts()


        for key, count in counts.items():
            tt = key+tt
    return tt


def generate_random_binary_string(numvars:int)->str:
    length = 2 ** numvars
    return ''.join(random.choice('01') for _ in range(length))


def term2MCT(term:str)->'QuantumCircuit':
    control_list,target_bit,control_signal = [i for i in range(len(term))],len(term),[]
    qc = QuantumCircuit(target_bit+1)
    for idx,c in enumerate(term):
        if c == '0':qc.x(idx)
    mcx = MCXGate(target_bit)
    qc.append(mcx,range(target_bit+1))
    for idx,c in enumerate(term):
        if c == '0':qc.x(idx)
    return qc

def synthesize_hypercube(basis:list,numvars:int)->'QuantumCircuit':
    qc = QuantumCircuit(numvars+1)
    if len(basis) - 1 == numvars:
        qc.x(numvars)
        return qc

    origin = basis[0]

    for k in range(numvars-1,-1,-1):
        if origin>>k&1:qc.x(numvars-1-k)

    basis = [i^origin for i in basis]


    identical_bits,signal = find_identical_bits(basis,numvars)


    basis = basis[1:]
    group_list = group_by_bit_positions(basis,numvars)

    for group in group_list:
        for target in group[1:]:
            qc.cx(group[0],target)


    for i in range(len(identical_bits)):
        if signal[i]==0:qc.x(identical_bits[i])
    for i in [i for group in group_list for i in group[1:]]:
        qc.x(i)

    control_bits = identical_bits + [i for group in group_list for i in group[1:]]
    mcx = MCXGate(len(control_bits))
    qc.append(mcx,control_bits+[numvars])
    for i in range(len(identical_bits)):
        if signal[i]==0:qc.x(identical_bits[i])
    for i in [i for group in group_list for i in group[1:]]:
        qc.x(i)

    for group in group_list:
        for target in group[1:]:
            qc.cx(group[0],target)

    for k in range(numvars-1,-1,-1):
        if origin>>k&1:qc.x(numvars-1-k)
    return qc


def check_k(k:int,minterms:list,numvars:int)->tuple:
    for basis in combinations(minterms, k+1):
        origin,in_set ,not_in_set = basis[0], list(basis), []
        transformation = [elem^origin for elem in basis[1:]]
        def check_bitwise_and_not_one(transformation):
            for a, b in combinations(transformation, 2):
                if (a & b):
                    return False
            return True
        if check_bitwise_and_not_one(transformation) != True:
            continue
        for add_time in range(2,k+1):
            for combo in combinations(transformation,add_time):
                cur = sum(combo) ^ origin
                if cur in minterms:
                    in_set.append(cur)
                else:
                    not_in_set.append(cur)
        if len(in_set) >= 2**k*3//4:
            circ = synthesize_hypercube(basis,numvars)
            minterms[:] = list(set(minterms) - set(in_set))
            minterms[:] = list(set(minterms) | set(not_in_set))
            return True,circ 
    return False,QuantumCircuit(numvars+1)


def f1(truth_table:str,numvars:int)->'QuantumCircuit':
    minterms = string2list(truth_table)
    tc = QuantumCircuit(numvars+1)
    while minterms:
        k = numvars - 2
        while k>=1:
            a,b = check_k(k,minterms,numvars)
            if a == False:
                k-=1
            else:
                tc = tc.compose(b)
            print(tc)
        if len(minterms):
            binary_str = bin(minterms[0])[2:]
            binary_str = '0'*(numvars-len(binary_str)) + binary_str
            tc = tc.compose(term2MCT(binary_str))
            minterms = []
    return tc



def get_qc_cost(qc:'QuantumCircuit',numvars:int)->list:
    ret = [0 for _ in range(numvars+1)]
    for gate in qc.data:
        ret[gate.operation.num_qubits - 1] += 1
    return ret

def get_dj_start(n:int):
    qc = QuantumCircuit(n+1,n)
    qc.x(n)
    for i in range(n+1):
        qc.h(i)
    return qc

def get_dj_end(n:int):
    qc = QuantumCircuit(n+1,n)
    for i in range(n):
        qc.h(i)
    qc.measure(range(n),range(n))
    return qc


def optimize_adjacent_x(circuit):
    new_circ = QuantumCircuit(*circuit.qregs)
    pending_x = {qubit: False for qubit in circuit.qubits}
    for instr in circuit.data:
        op = instr.operation
        qubits = instr.qubits
        clbits = instr.clbits
        if op.name == 'x' and len(qubits) == 1:
            q = qubits[0]
            if pending_x[q]:
                pending_x[q] = False
            else:
                pending_x[q] = True
        else:
            for q in qubits:
                if isinstance(q, Qubit) and pending_x[q]:
                    new_circ.x(q)
                    pending_x[q] = False
            new_circ.append(op, qubits, clbits)
    for qubit in circuit.qubits:
        if pending_x[qubit]:
            new_circ.x(qubit)
    return new_circ


def optimize_cnot_x_by_qubit(circuit: QuantumCircuit) -> QuantumCircuit:
    instructions = list(circuit.data)
    to_remove = set()
    for q in range(circuit.num_qubits):
        ops_on_q = [(i, inst) for i, inst in enumerate(instructions) if circuit.qubits[q] in inst.qubits]
        for i in range(len(ops_on_q) - 2):
            idx1, inst1 = ops_on_q[i]
            idx2, inst2 = ops_on_q[i + 1]
            idx3, inst3 = ops_on_q[i + 2]
            if (isinstance(inst1.operation, XGate) and
                isinstance(inst2.operation, MCXGate) and
                isinstance(inst3.operation, XGate) and
                inst2.qubits[-1] == circuit.qubits[q] and
                inst1.qubits[0] == circuit.qubits[q] and
                inst3.qubits[0] == circuit.qubits[q]):
                to_remove.update({idx1, idx3})
                break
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



def greedy_alg_v1(tt:str, numvars:int)->'QuantumCircuit':
    qc = f1(tt,numvars)
    qc = optimize_adjacent_x(qc)
    return qc