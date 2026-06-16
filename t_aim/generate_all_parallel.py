import itertools
import copy
from itertools import combinations
import math
import sys
sys.path.append('../')
import mylib
from mylib.package.functional import cirq_to_truth_table, string2list, synthesize_hypercube,get_cost
from mylib.package.optimal_functions import merge_tow_minterm
from mylib.package.functional import term2MCT
import mylib
from mylib.package.functional import int_to_binary, synthesize_hypercube,get_cost
from mylib.package.optimal_functions import merge_tow_minterm
from mylib.package.functional import term2MCT
from mylib.package.z import f2
import numpy as np
from itertools import zip_longest

t_cost = [0,0,7,16,24,32,40,48,56]
h_cost = [0,0,2,6,20,28,36,44,42]
sigle_gate_cost = [1,0,9,22,44,60,76,92,108]
cnot_cost = [0,1,6,14,10,14,18,22,26]
ancillary_cost = [0,0,0,1,1,2,2,3,3]


def generate_combinations(lst, n): # 在list中产生n个元素的组合
    return [list(comb) for comb in itertools.combinations(lst, n)]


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


def generate_all_parallel(dimension): # 生成dimension下的所有parallel
    # dimension <= 6
    filename = f'n={dimension}_all_parallel.txt'
    with open(filename, 'w') as file:

        s = [_ for _ in range(2**dimension)]
        # 初始化幂集为空集的集合
        powerset = []
        
        for k in range(dimension+1):
            combinations = generate_combinations(s,k+1)
            for comb in combinations:
                if generate_parallel(comb):
                    print(comb)
                    if len(comb) == 1: qc = term2MCT(int_to_binary(comb[0],dimension)).mct_to_cirq()
                    elif len(comb) == 2: qc = merge_tow_minterm(comb[0],comb[1],dimension).block_to_cirq()
                    else: qc = synthesize_hypercube(comb,dimension)
                    tt = cirq_to_truth_table(qc,dimension)
                    qc_cost = f2(string2list(tt),dimension)
                    
                    t_num = sum([a * b for a, b in zip_longest(qc_cost, t_cost, fillvalue=0)])
                    h_num = sum([a * b for a, b in zip_longest(qc_cost, h_cost, fillvalue=0)])
                    sigle_gate_num = sum([a * b for a, b in zip_longest(qc_cost, sigle_gate_cost, fillvalue=0)])
                    cnot_num = sum([a * b for a, b in zip_longest(qc_cost, cnot_cost, fillvalue=0)])
                    ancillary_num = sum([a * b for a, b in zip_longest(qc_cost, ancillary_cost, fillvalue=0)])

                    
                    file.write(','.join(map(str, generate_parallel(comb))) + f' {t_num} {str(sigle_gate_num)} {str(cnot_num)} {str(ancillary_num)}\n')


def read_file(file_name):
    with open(file_name, 'r') as file:
        for line in file:
            # 移除行末的换行符和多余的空白字符
            line = line.strip()
            
            # 按空格分割，list_part 是逗号分割的列表部分，num1 和 num2 是两个数字
            list_part, num1, num2, num3 = line.split()

            # 将 list_part 按逗号分割并转为整数列表
            list_part = [int(x) for x in list_part.split(',')]
            
            # 将 num1 和 num2 转换为整数
            num1 = int(num1)
            num2 = int(num2)
            num3 = int(num3)
            # 打印结果，或者将它们存储到某个数据结构中
            print(f"List: {list_part}, num1: {num1}, num2: {num2}, num3:{num3}")


# 示例
dim  = 7

generate_all_parallel(dim)

# 打开文件并逐行读取

# file_name = 'n=2_all_parallel.txt'
# read_file(file_name)
