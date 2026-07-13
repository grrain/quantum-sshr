import copy
import itertools
import sys
sys.path.append('../q_lib')

from package.functional import f1, get_qc_cost,qc_to_truth_table,generate_random_binary_string,string2list,optimize_adjacent_x
from qiskit import transpile
from qiskit.transpiler.passes import Optimize1qGates,BasisTranslator
from qiskit import QuantumCircuit
from qiskit.circuit import Qubit
import time
from qiskit.circuit.equivalence_library import StandardEquivalenceLibrary as std_eqlib
from qiskit.transpiler import PassManager
from qiskit.converters import circuit_to_dag

N = 9

t_cost = [0,0,7,16,24,32,40,48,56,64]
h_cost = [0,0,2,6,20,28,36,44,42]
sigle_gate_cost = [1,0,9,22,44,60,76,92,108,124]
cnot_cost = [0,1,6,14,10,14,18,22,26,30]
ancillary_cost = [0,0,0,1,1,2,2,3,3,4]

s = [_ for _ in range(2**N)]
print(s)

def generate_combinations(lst, n):
    return [list(comb) for comb in itertools.combinations(lst, n)]

print(generate_combinations(s,2))

def count_ones(n):
    n = (n & 0x55555555) + ((n >> 1) & 0x55555555)
    n = (n & 0x33333333) + ((n >> 2) & 0x33333333)
    n = (n & 0x0F0F0F0F) + ((n >> 4) & 0x0F0F0F0F)
    n = (n & 0x00FF00FF) + ((n >> 8) & 0x00FF00FF)
    n = (n & 0x0000FFFF) + ((n >> 16) & 0x0000FFFF)
    return n

def generate_parallel(minterms:list):
    k = len(minterms) - 1
    basis = copy.deepcopy(minterms)
    origin,in_set ,not_in_set = basis[0], list(basis), []
    transformation = [elem^origin for elem in basis[1:]]

    def check_law(transformation):
        res = 0
        ones = 0
        for cur in transformation:
            res ^= cur
            ones += count_ones(cur)
        return count_ones(res) == ones

    if check_law(transformation) != True:return None

    for add_time in range(2, k+1):
        for combo in itertools.combinations(transformation, add_time):
            cur = sum(combo) ^ origin
            if cur in minterms:
                in_set.append(cur)
            else:
                not_in_set.append(cur)
    ret = basis
    ret.extend(not_in_set)
    return ret


def generate_all_parallel(dimension):
    filename = f'new={dimension}_continue_all_parallel.txt'
    with open(filename, 'w') as file:
        s = [_ for _ in range(2**dimension)]
        powerset = []
        for k in range(dimension+1):
            combinations = generate_combinations(s, k+1)
            for comb in combinations:
                if generate_parallel(comb):
                    print(comb)
                    file.write(','.join(map(str, generate_parallel(comb))) + '\n')


generate_all_parallel(N)