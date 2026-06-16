from itertools import combinations, zip_longest
import cirq
from .circuit import *
import random
import math
from .optimal_functions import *

def int_to_binary(num: int, length:int) -> str:
    """ convert_to_binary
    将一个数字转为二进制,并且通过补0限定位数
    :param num: 
    :param length: 
    :return: 
    """
    binary_str = format(num, 'b')  # 将数字转换为二进制字符串
    if len(binary_str) < length:
        binary_str = '0' * (length - len(binary_str)) + binary_str  # 在前面补零
    return binary_str


def string2list(truth_table:str):
        index_list = []
        for i, bit in enumerate(reversed(truth_table)):
            if bit == '1':
                index_list.append(i)
        return index_list


def list2string(index_list:list,dimension:int):
    n = 2**dimension
    binary_string = ['0'] * n  # 创建一个长度为16的列表,初始值全部为0
    for index in index_list:
        if 0 <= index < n:
            binary_string[n - 1 - index] = '1'  # 将对应索引位置设为1
    return ''.join(binary_string)  # 将列表转换为字符串


def add_lists_inplace(list1, list2):
    """list1+=list2"""
    # 确保两个列表长度相同
    if len(list1) != len(list2):
        raise ValueError("两个列表长度不一致")

    # 对应位置的元素相加并直接修改 list1
    for i in range(len(list1)):
        list1[i] += list2[i]


def find_identical_bits(numbers:list,dimension:int)->tuple:
    """
    查找一组整数在二进制表示中完全相同的位。

    参数：
    numbers (list of int): 要检查的整数列表。

    返回：
    list of int: 所有整数在二进制表示中完全相同的位的位置(0 表示最低有效位)。和对应信号
    """
    if not numbers:
        return []
    # 找到所有整数的最大二进制长度
    max_length = dimension

    identical_bits,signal = [], []

    # 检查每一位(从最低有效位到最高有效位)
    for k in range(max_length):
        # 提取第 k 位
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
    """随机生成真值表"""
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
    # 改变坐标基础
    for k in range(dimension-1,-1,-1):
        if origin>>k&1:circ.append(cirq.X(qubits[dimension-1-k]))

    # 改变基
    basis = basis[1:]
    basis = [i^origin for i in basis]
    # print(basis)
    # 求通用的控制位
    identical_bits,signal = find_identical_bits(basis,dimension)
    # print(identical_bits,signal) # 这俩是通用的控制位和控制信号

    # 分组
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
    # print(group_list)
    # CNOT
    for group in group_list:
        for target in group[1:]:
            circ.append(cirq.CX(qubits[group[0]],qubits[target]))
    # print(circ)
    #增加MCT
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
    # print(circ)
    # CNOT恢复
    for group in group_list:
        for target in group[1:]:
            circ.append(cirq.CX(qubits[group[0]],qubits[target]))
    # circ.append(cirq.measure(qubits[dimension]))
    # 恢复坐标基础
    for k in range(dimension-1,-1,-1):
        if origin>>k&1:circ.append(cirq.X(qubits[dimension-1-k]))
    # print(circ)
    return circ


def check_k(k:int,minterms:list,dimension:int)->tuple:
    """这个k是超参数
        下面的判断也是超参数
    """
    for basis in combinations(minterms, k+1): # basis中第一个数为坐标起点
        origin,in_set ,not_in_set = basis[0], list(basis), []
        transformation = [elem^origin for elem in basis[1:]] # 变换后的基
        def check_bitwise_and_not_one(transformation):# 基的与 为1，说明不构成基
            for a, b in combinations(transformation, 2):
                if (a & b):
                    return False
            return True
        if check_bitwise_and_not_one(transformation) != True:continue
        for add_time in range(2,k+1):
            for combo in combinations(transformation,add_time):
                cur = sum(combo) ^ origin # 这个应该是向量求和，这个sum 还有待商榷 应该异或并且没有2=1+1出现
                if cur in minterms:in_set.append(cur)
                else:not_in_set.append(cur)
        """这里也有一个超参数"""
        if len(in_set) > 2**k*2//3:
            circ = synthesize_hypercube(basis,dimension)
            # print(circ)
            minterms[:] = list(set(minterms) - set(in_set))
            minterms[:] = list(set(minterms) | set(not_in_set))
            return True,circ 
    return False,cirq.Circuit()


def f1(minterms:list,dimension:int):
    """超参数一大堆"""
    total_circuit = cirq.Circuit()
    while minterms:
        t,flag = 1,True # 这个k很有用，影响速度
        while flag:
            k = dimension-1
            while k>1:
                a,b = check_k(k,minterms,dimension)
                if a == False:k-=1
                else:
                    total_circuit += b
                    flag = False
            else: # 平行四边形都没了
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
            # print(total_circuit)
            print(string2list(cirq_to_truth_table(total_circuit,dimension)))
    return total_circuit



def get_cost(circ:"cirq.Circuit",dimension:int)->list: # 依次为x,cx,ccx,ccx
    ret = [0 for _ in range(dimension+1)]
    for blk in circ:
        # print(blk)
        for i in blk:
            # print(i,i.qubits,len(i.qubits))
            ret[len(i.qubits)-1] += 1
    return ret


