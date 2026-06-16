# from .circuit import *
from itertools import combinations
import qiskit
from qiskit import QuantumCircuit
from qiskit.circuit.library import MCXGate,XGate
# def int_to_binary(num: int, length:int) -> str:
#     """ convert_to_binary
#     将一个数字转为二进制,并且通过补0限定位数
#     :param num: 
#     :param length: 
#     :return: 
#     """
#     binary_str = format(num, 'b')  # 将数字转换为二进制字符串
#     if len(binary_str) < length:
#         binary_str = '0' * (length - len(binary_str)) + binary_str  # 在前面补零
#     return binary_str


# def find_xor_positions(num1: int, num2: int,dimension:int) -> tuple:
#     """
#     找到两个数字二进制异或之后相同和不同的位
#     :param num1: 
#     :param num2: 
#     :return: 异或为0和1的下标的list
#     """
#     # 对两个数字进行异或操作
#     xor_result = num1 ^ num2

#     # 将异或结果转换为二进制字符串
#     xor_binary = int_to_binary(xor_result,length=dimension)  # [2:]用于去除二进制前缀"0b"
#     # 初始化一个空列表,用于存储异或结果为0的位置
#     zero_positions = []
#     one_positions = []
#     # 遍历二进制字符串,找到位为0的位置
#     for i in range(len(xor_binary)):
#         if xor_binary[i] == '0':
#             zero_positions.append(i)  # 注意索引从右往左,需要做相应的转换
#         else:
#             one_positions.append(i)
#     return zero_positions, one_positions


# def min_xor_value_and_remaining(a, b, c, d) -> tuple:
#     """
#     得到四个数字中异或值中1最少的情况(汉明距离最小)(好像可以用字典树来优化)
#     :param a: 
#     :param b: 
#     :param c: 
#     :param d: 
#     :return: 
#     """
#     min_xor_count = float('inf')
#     min_xor_pair = None
#     remaining_values = []

#     nums = [a, b, c, d]

#     for i in range(len(nums)):
#         for j in range(i + 1, len(nums)):
#             xor_result = nums[i] ^ nums[j]
#             xor_count = bin(xor_result).count('1')
#             if xor_count < min_xor_count:
#                 min_xor_count = xor_count
#                 min_xor_pair = [nums[i], nums[j]]
#                 remaining_values = [num for idx, num in enumerate(nums) if idx not in (i, j)]

#     return min_xor_pair, remaining_values

# # def merge_tow_minterm(num1: int, num2: int, numvars=4)->QuantumCircuit:
# #     qc = QuantumCircuit(numvars + 1)
# #     control_list, control_signal, remain = [], [], []
# #     # 将异或结果转换为二进制字符串
# #     xor_binary = int_to_binary(num1 ^ num2,length=numvars)
# #     s1 = int_to_binary(num1,length=numvars)
# #     # s2 = int_to_binary(num2,length=numvars)

# #     for i,c in enumerate(xor_binary):
# #         if c == '0':
# #             control_list.append(i)
# #             control_signal.append(1 if s1[i] == '1' else 0)
# #         else: remain.append(i)

# #     for i,target in enumerate(remain):
# #         if i == 0: continue
# #         qc.cx(remain[0],target)
# #         control_list.append(target)
# #         control_signal.append(0 if s1[0] == s1[target] else 1)


# #     mcx = MCXGate(len(control_list))
# #     for i,signal in enumerate(control_signal):
# #         if signal == 0:
# #             qc.x(control_list[i])
    
# #     qc.append(mcx,control_list+[numvars])

# #     for i,signal in enumerate(control_signal):
# #         if signal == 0:
# #             qc.x(control_list[i])

# #     for i,target in enumerate(remain):
# #         if i == 0: continue
# #         qc.cx(remain[0],target)
# #         control_list.append(target)
# #         control_signal.append(0 if s1[0] == s1[target] else 1)
# #     return qc
# #     pass

# def merge_tow_minterm(num1: int, num2: int, dimension=4) -> BLOCK:
#     """
#     合并两个最小项,返回生成的block
#     :param num1: 
#     :param num2: 
#     :return: 
#     """

#     mct_list = []
#     control_list, control_signal = [], []
#     zero_positions, one_positions = find_xor_positions(num1, num2,dimension)

#     for i in range(1, len(one_positions)):  # 根据异或为1的位置生成cnot门
#         mct = MCT([one_positions[0]], one_positions[i], [1])
#         mct_list.append(mct)

#     control_list = zero_positions + one_positions[1:]  # 生成控制位的列表

#     b_num1 = int_to_binary(num1,length=dimension)  # 根据num1的二进制来生成控制信号序列

#     for i in zero_positions:  # 根据相同位生成控制信号序列
#         control_signal.append(int(b_num1[i]))
#     for i in range(1, len(one_positions)):  # 根据不同位生成控制信号序列
#         idx1, idx2 = one_positions[0], one_positions[i]
#         if b_num1[idx1] == b_num1[idx2]:
#             control_signal.append(0)
#         else:
#             control_signal.append(1)
#     mct_list.append(MCT(control_list, dimension, control_signal).sort())  #添加三控门

#     for elem in one_positions[-1:0:-1]:
#         mct = MCT([one_positions[0]],elem,[1])
#         mct_list.append(mct)
#     # for i in range(1, len(one_positions)):  # 生成cnot门
#     #     mct = MCT([one_positions[0]], one_positions[i], [1])
#     #     mct_list.append(mct)
#     return BLOCK(mct_list)


# def merge_parallelogram(num1: int, num2: int, num3: int, num4: int,dimension=4) -> BLOCK:
#     """
#     合并平行四边形
#     :param num1: 
#     :param num2: 
#     :param num3: 
#     :param num4: 
#     :return: 
#     """
#     block1 = merge_tow_minterm(num1, num2,dimension)
#     block2 = merge_tow_minterm(num3, num4,dimension)
#     ret_block = BLOCK()

#     # 删除相邻的相同的门
#     while len(block1.mct_list) and len(block2.mct_list) and block1.mct_list[-1] == block2.mct_list[0]:
#         block1.mct_list.pop(-1)
#         block2.mct_list.pop(0)

#     #尝试合成最近的两个MCT
#     if len(block1.mct_list) and len(block2.mct_list):
#         pre_mct, post_mct = block1.mct_list[-1], block2.mct_list[0]
#         if pre_mct.control_list == post_mct.control_list and pre_mct.target_bit == post_mct.target_bit:
#             block1.mct_list.pop(-1)
#             block2.mct_list.pop(0)
#             new_mct_list = pre_mct.merge_mct(post_mct)
#             block1.mct_list += new_mct_list

#     # 生成新的block
#     ret_block = BLOCK(block1.mct_list + block2.mct_list)

#     return ret_block


# def merge_four_minterm(num1: int, num2: int, num3: int, num4: int,dimension=4) -> tuple:
#     """
#     合并4个最小项(不能平行)
#     :param num1: 
#     :param num2: 
#     :param num3: 
#     :param num4: 
#     :return: 
#     """
#     if num1^num2^num3^num4 == 0:
#         return [merge_parallelogram(num1,num2,num3,num4,dimension)]
#     min_xor_pair, remaining_values = min_xor_value_and_remaining(num1, num2, num3, num4)
#     xor_value = min_xor_pair[0] ^ min_xor_pair[1]  # 这里可以视作两个值的二进制减法
#     new_value = remaining_values[0] ^ xor_value
#     block1 = merge_tow_minterm(remaining_values[1], new_value,dimension)
#     block2 = merge_parallelogram(*min_xor_pair, remaining_values[0], new_value,dimension)
#     return block1, block2


# def find_xor_zero_values(input_list: list) -> tuple:
#     """
#     找到input_list中异或值为0的4个值(即平行四边形)
#     :param input_list: 
#     :return: 
#     """


#     # 遍历所有可能的组合
#     for combo in combinations(input_list, 4):
#         xor_result = combo[0] ^ combo[1] ^ combo[2] ^ combo[3]
#         if xor_result == 0:
#             remaining_values = [value for value in input_list if value not in combo]
#             return combo, remaining_values

#     return None, None  # 如果找不到符合条件的组合,则返回空值


# def sysnthesis_4bit_djbox(id: list) -> CIRCUIT:
#     """
#     合成4bit的djbox,输入为8个最小项
#     :param id: 
#     :return: 
#     """
#     return_block_list = []
#     combo, remaining_values = find_xor_zero_values(id)
#     return_block_list.append(merge_parallelogram(*combo))
#     if remaining_values[0] ^ remaining_values[1] ^ remaining_values[2] ^ remaining_values[3] == 0:
#         return_block_list.append(merge_parallelogram(*remaining_values))
#     else:
#         return_block_list.extend(merge_four_minterm(*remaining_values))
#     return CIRCUIT(return_block_list)

