from itertools import combinations, zip_longest
import cirq
from .circuit import *
import random
import math
from .optimal_functions import *

def int_to_binary(num: int, length:int) -> str:
    binary_str = format(num, 'b')
    if len(binary_str) < length:
        binary_str = '0' * (length - len(binary_str)) + binary_str
    return binary_str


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


def cirq_to_truth_table(c:"cirq.Circuit",dimension:int)->str:  
    qubits = cirq.LineQubit.range(dimension+1)
    def get_test_base():
        test_base = []
        for  i in range(2**dimension):
            block = cirq.Circuit()
            for idx,c in enumerate(int_to_binary(i,dimension)):
                if c == '1':
                    block.append(cirq.X(qubits[idx]))
            test_base.append(block)
        return test_base
    test_base = get_test_base()
    z = cirq.Circuit()
    z += c
    z.append(cirq.measure(qubits[dimension]))
    simulator = cirq.Simulator()
    ret_string = ''
    for base in test_base:
        circuit = base + z
        run_result = simulator.run(circuit, repetitions=1)
        ret_string += str(run_result)[-1]
    return ret_string[::-1]


def generate_random_binary_string(dimension:int)->str:
    length = 2 ** dimension
    return ''.join(random.choice('01') for _ in range(length))


def term2MCT(term:str)->"MCT":
    control_list,target_bit,control_signal = [i for i in range(len(term))],len(term),[]
    for idx,c in enumerate(term):
        control_signal.append(int(c))
    return MCT(control_list,target_bit,control_signal)


def synthesize_hypercube(basis:list,dimension:int)->"cirq.Circuit":
    qubits = cirq.LineQubit.range(dimension+1)
    circ = cirq.Circuit()
    origin = basis[0]
    for k in range(dimension-1,-1,-1):
        if origin>>k&1:circ.append(cirq.X(qubits[dimension-1-k]))
    basis = basis[1:]
    basis = [i^origin for i in basis]
    identical_bits,signal = find_identical_bits(basis,dimension)
    group_list = []
    pre_zeros,pre_ones = [], []
    for vector in basis:
        zeros,ones = [], []
        for k in range(dimension-1,-1,-1):
            if vector>>k&1:
                ones.append(dimension-1-k)
            else:
                zeros.append(dimension-1-k)
        if not pre_zeros:
            pre_zeros,pre_ones = zeros,ones
            continue
        if all(elem in pre_zeros for elem in zeros):group_list.append(zeros)
        elif all(elem in pre_ones for elem in zeros):group_list.append(zeros)
        elif all(elem in pre_zeros for elem in ones):group_list.append(ones)
        elif all(elem in pre_ones for elem in ones):group_list.append(ones)
    if group_list[0][0] in pre_zeros:group_list.append(pre_ones)
    else: group_list.append(pre_zeros)
    for group in group_list:
        for target in group[1:]:
            circ.append(cirq.CX(qubits[group[0]],qubits[target]))
    mct_cirq = cirq.ControlledGate(sub_gate=cirq.X, num_controls=dimension-len(basis))
    for i in range(len(identical_bits)):
        if signal[i]==0:circ.append(cirq.X(qubits[identical_bits[i]]))
    for q in [qubits[i] for group in group_list for i in group[1:]]:
        circ.append(cirq.X(q))
    control_bits = [qubits[i] for i in identical_bits] + [qubits[i] for group in group_list for i in group[1:]]
    circ.append(mct_cirq(*control_bits,qubits[dimension]))
    for i in range(len(identical_bits)):
        if signal[i]==0:circ.append(cirq.X(qubits[identical_bits[i]]))
    for q in [qubits[i] for group in group_list for i in group[1:]]:
        circ.append(cirq.X(q))
    for group in group_list:
        for target in group[1:]:
            circ.append(cirq.CX(qubits[group[0]],qubits[target]))
    for k in range(dimension-1,-1,-1):
        if origin>>k&1:circ.append(cirq.X(qubits[dimension-1-k]))
    return circ


def check_k(k:int,minterms:list,dimension:int)->tuple:
    for basis in combinations(minterms, k+1):
        origin,in_set ,not_in_set = basis[0], list(basis), []
        transformation = [elem^origin for elem in basis[1:]]
        def check_bitwise_and_not_one(transformation):
            for a, b in combinations(transformation, 2):
                if (a & b):
                    return False
            return True
        if check_bitwise_and_not_one(transformation) != True:continue
        for add_time in range(2,k+1):
            for combo in combinations(transformation,add_time):
                cur = sum(combo) ^ origin
                if cur in minterms:in_set.append(cur)
                else:not_in_set.append(cur)
        if len(in_set) > 2**k*2//3:
            circ = synthesize_hypercube(basis,dimension)
            minterms[:] = list(set(minterms) - set(in_set))
            minterms[:] = list(set(minterms) | set(not_in_set))
            return True,circ 
    return False,cirq.Circuit()


def f1(minterms:list,dimension:int):
    total_circuit = cirq.Circuit()
    while minterms:
        t,flag = 1,True
        while flag:
            k = dimension-1
            while k>1:
                a,b = check_k(k,minterms,dimension)
                if a == False:k-=1
                else:
                    total_circuit += b
                    flag = False
            else:
                while len(minterms)>=4:
                    total_circuit += CIRCUIT(merge_four_minterm(minterms[-1],minterms[-2],minterms[-3],minterms[-4],dimension)).circuit_to_cirq()
                    del minterms[-4:]
                while len(minterms)>=2:
                    total_circuit += merge_tow_minterm(minterms[-1],minterms[-2],dimension).block_to_cirq()
                    del minterms[-2:]
                if len(minterms):
                    binary_str = bin(minterms[0])[2:]
                    binary_str = '0'*(dimension-len(binary_str)) + binary_str
                    new_mct = term2MCT(binary_str)
                    total_circuit += new_mct.mct_to_cirq()
                    minterms = []
                print(string2list(cirq_to_truth_table(total_circuit,dimension)))
                break
            print(string2list(cirq_to_truth_table(total_circuit,dimension)))
    return total_circuit


def get_cost(circ:"cirq.Circuit",dimension:int)->list:
    ret = [0 for _ in range(dimension+1)]
    for blk in circ:
        for i in blk:
            ret[len(i.qubits)-1] += 1
    return ret


