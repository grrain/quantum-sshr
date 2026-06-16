from itertools import combinations, zip_longest
import qiskit
from qiskit.circuit import Qubit
from qiskit_aer import Aer,AerSimulator
from qiskit.visualization import plot_histogram
from qiskit.circuit.library import MCXGate,XGate
# from .circuit import *
import random
import math
from .optimal_functions import *

def int_to_binary(number: int, length:int) -> str:
    """ convert_to_binary
    将一个数字转为二进制,并且通过补0限定位数
    :param num: 
    :param length: 
    :return: 
    """
    binary_str = format(number, 'b')  # 将数字转换为二进制字符串
    if len(binary_str) < length:
        binary_str = '0' * (length - len(binary_str)) + binary_str  # 在前面补零
    return binary_str

def group_by_bit_positions(numbers,numvars):
    numbers = [int_to_binary(number,numvars) for number in numbers]
    result = []
    # 遍历每个二进制数
    for index, number in enumerate(numbers):
        cur = []
        # 逐位检查每个数字
        for bit_position, bit in enumerate(number):  # 从右到左检查
            if bit == '1':  # 如果是 '1'，且不在之前的分组中，记录该位置
                flag = True
                for pre in result:
                    if bit_position in pre:flag = False # 若在之前的分组，则跳过
                if flag:cur.append(bit_position) # 如果不在则记录  
        if cur != []: result.append(cur)
    return result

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


def qc_to_truth_table(qc:"QuantumCircuit",numvars:int):
    tt = ''
    def create_circuit_with_x_gates(n):
        ret_list = []
        # 计算需要的量子比特数量
        num_qubits = n + 1

        # 生成从 0 到 2^n - 1 的序列
        for i in range(2**n):
            # 创建量子电路
            qc = QuantumCircuit(num_qubits,1)
            # 获取当前数字 i 的二进制表示
            binary_repr = format(i, f'0{n}b')  # 使用填充0来确保长度为 n
            # 根据二进制表示添加 X 门
            for j in range(n):
                if binary_repr[j] == '1':
                    qc.x(j)  # 在量子比特 j 上添加 X 门
            ret_list.append(qc)
        # 返回量子电路
        return ret_list
    qc_list = create_circuit_with_x_gates(numvars)
    
    for qc_base in qc_list:
        qc_combined = qc_base.compose(qc)
        qc_combined.measure([numvars],[0])

        # 使用 Aer 模拟器运行电路
        simulator = Aer.get_backend('qasm_simulator')
        sim_result = simulator.run(qc_combined,shots=1).result()
        counts = sim_result.get_counts()


        # 打印输出概率分布
        for key, count in counts.items():
            tt = key+tt
            # print(f"Measurement {key}: {count}")

        # # 绘制直方图显示结果
        # # plot_histogram(counts)


        # # 输出测量结果
        # print("\n测量结果:")
        # print(counts)
        # qc_combined.draw('mpl')
    return tt


def generate_random_binary_string(numvars:int)->str:
    """随机生成真值表"""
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
    if len(basis) - 1 == numvars: # 特判包含所有最小项的情况
        qc.x(numvars)
        return qc

    # identical_bits,signal = find_identical_bits(basis,numvars)
    origin = basis[0]
    # 改变坐标基础
    for k in range(numvars-1,-1,-1):
        if origin>>k&1:qc.x(numvars-1-k) #circ.append(cirq.X(qubits[numvars-1-k]))

    # 改变基
    # basis = basis[1:]
    basis = [i^origin for i in basis]

    # 求通用的控制位
    identical_bits,signal = find_identical_bits(basis,numvars)


    basis = basis[1:] # 得到向量
    # 分组
    group_list = group_by_bit_positions(basis,numvars)
    # print(group_list)
    # CNOT
    for group in group_list:
        for target in group[1:]:
            qc.cx(group[0],target)

    #增加MCT
    # mct_cirq = cirq.ControlledGate(sub_gate=cirq.X, num_controls=numvars-len(basis))
    for i in range(len(identical_bits)):
        if signal[i]==0:qc.x(identical_bits[i]) #circ.append(cirq.X(qubits[identical_bits[i]])) 
    for i in [i for group in group_list for i in group[1:]]:
        qc.x(i)

    control_bits = identical_bits + [i for group in group_list for i in group[1:]]
    mcx = MCXGate(len(control_bits))
    # print(control_bits)
    qc.append(mcx,control_bits+[numvars])
    for i in range(len(identical_bits)):
        if signal[i]==0:qc.x(identical_bits[i])
    for i in [i for group in group_list for i in group[1:]]:
        qc.x(i)

    # CNOT恢复
    for group in group_list:
        for target in group[1:]:
            qc.cx(group[0],target)
    # 恢复坐标基础
    for k in range(numvars-1,-1,-1):
        if origin>>k&1:qc.x(numvars-1-k)
    return qc


def check_k(k:int,minterms:list,numvars:int)->tuple:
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
        if len(in_set) >= 2**k*3//4:
            circ = synthesize_hypercube(basis,numvars)
            minterms[:] = list(set(minterms) - set(in_set))
            minterms[:] = list(set(minterms) | set(not_in_set))
            return True,circ 
    return False,QuantumCircuit(numvars+1)


def f1(truth_table:str,numvars:int)->'QuantumCircuit':
    """超参数一大堆,但是没使用任意4个minterm的策略,所以结果会差"""
    minterms = string2list(truth_table)
    tc = QuantumCircuit(numvars+1)
    while minterms:
        k = numvars - 2# 这个k很有用，影响速度
        while k>=1:
            a,b = check_k(k,minterms,numvars)
            if a == False:k-=1
            else:
                # total_circuit += b
                tc = tc.compose(b)
            print(tc)
        if len(minterms):
            binary_str = bin(minterms[0])[2:]
            binary_str = '0'*(numvars-len(binary_str)) + binary_str
            tc = tc.compose(term2MCT(binary_str))
            minterms = []
    return tc



def get_qc_cost(qc:'QuantumCircuit',numvars:int)->list:# 依次为x,cx,ccx,ccx
    ret = [0 for _ in range(numvars+1)]
    for gate in qc.data:
        # print('aaa',gate.operation.num_qubits,gate.qubits,gate.clbits)
        ret[gate.operation.num_qubits - 1] += 1
    return ret

def get_dj_start(n:int):
    '''
    使用qc= qc.compose(get_dj_start(n))进行拼接
    '''
    qc = QuantumCircuit(n+1,n)
    qc.x(n)
    for i in range(n+1):
        qc.h(i)
    return qc

def get_dj_end(n:int):
    '''
    使用qc= qc.compose(get_dj_end(n))进行拼接
    '''
    qc = QuantumCircuit(n+1,n)
    for i in range(n):
        qc.h(i)
    qc.measure(range(n),range(n))
    return qc


def optimize_adjacent_x(circuit):
    '''
    删除相邻的X门
    '''
    # 创建新电路，保留原电路的量子寄存器和经典寄存器
    new_circ = QuantumCircuit(*circuit.qregs)
    # 初始化pending_x字典，跟踪每个量子位是否有未配对的X门
    pending_x = {qubit: False for qubit in circuit.qubits}
    
    # 遍历原电路的每个指令
    for instr in circuit.data:
        op = instr.operation
        qubits = instr.qubits
        clbits = instr.clbits
        
        # 检查是否为单量子位X门
        if op.name == 'x' and len(qubits) == 1:
            q = qubits[0]
            if pending_x[q]:
                # 找到配对的X门，取消添加，并重置pending_x
                pending_x[q] = False
            else:
                # 标记当前量子位有待处理的X门
                pending_x[q] = True
        else:
            # 处理非X门：提交所有相关量子位的pending_x
            for q in qubits:
                if isinstance(q, Qubit) and pending_x[q]:
                    new_circ.x(q)
                    pending_x[q] = False
            # 添加当前指令到新电路
            new_circ.append(op, qubits, clbits)
    
    # 处理所有剩余的pending_x
    for qubit in circuit.qubits:
        if pending_x[qubit]:
            new_circ.x(qubit)
    
    return new_circ


def optimize_cnot_x_by_qubit(circuit: QuantumCircuit) -> QuantumCircuit:
    '''优化 X-CX-X的情况'''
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
                isinstance(inst2.operation, MCXGate) and
                isinstance(inst3.operation, XGate) and
                inst2.qubits[-1] == circuit.qubits[q] and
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
    '''递归优化所有 X-CX-X的情况'''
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