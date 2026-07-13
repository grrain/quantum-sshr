from .circuit import *
from itertools import combinations

def int_to_binary(num: int, length:int) -> str:
    binary_str = format(num, 'b')
    if len(binary_str) < length:
        binary_str = '0' * (length - len(binary_str)) + binary_str
    return binary_str

def find_xor_positions(num1: int, num2: int,dimension:int) -> tuple:
    xor_result = num1 ^ num2
    xor_binary = int_to_binary(xor_result,length=dimension)
    zero_positions = []
    one_positions = []
    for i in range(len(xor_binary)):
        if xor_binary[i] == '0':
            zero_positions.append(i)
        else:
            one_positions.append(i)
    return zero_positions, one_positions

def min_xor_value_and_remaining(a, b, c, d) -> tuple:
    min_xor_count = float('inf')
    min_xor_pair = None
    remaining_values = []
    nums = [a, b, c, d]
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            xor_result = nums[i] ^ nums[j]
            xor_count = bin(xor_result).count('1')
            if xor_count < min_xor_count:
                min_xor_count = xor_count
                min_xor_pair = [nums[i], nums[j]]
                remaining_values = [num for idx, num in enumerate(nums) if idx not in (i, j)]
    return min_xor_pair, remaining_values

def merge_tow_minterm(num1: int, num2: int, dimension=4) -> BLOCK:
    mct_list = []
    control_list, control_signal = [], []
    zero_positions, one_positions = find_xor_positions(num1, num2,dimension)
    for i in range(1, len(one_positions)):
        mct = MCT([one_positions[0]], one_positions[i], [1])
        mct_list.append(mct)
    control_list = zero_positions + one_positions[1:]
    b_num1 = int_to_binary(num1,length=dimension)
    for i in zero_positions:
        control_signal.append(int(b_num1[i]))
    for i in range(1, len(one_positions)):
        idx1, idx2 = one_positions[0], one_positions[i]
        if b_num1[idx1] == b_num1[idx2]:
            control_signal.append(0)
        else:
            control_signal.append(1)
    mct_list.append(MCT(control_list, dimension, control_signal).sort())
    for elem in one_positions[-1:0:-1]:
        mct = MCT([one_positions[0]],elem,[1])
        mct_list.append(mct)
    return BLOCK(mct_list)

def merge_parallelogram(num1: int, num2: int, num3: int, num4: int,dimension=4) -> BLOCK:
    block1 = merge_tow_minterm(num1, num2,dimension)
    block2 = merge_tow_minterm(num3, num4,dimension)
    while len(block1.mct_list) and len(block2.mct_list) and block1.mct_list[-1] == block2.mct_list[0]:
        block1.mct_list.pop(-1)
        block2.mct_list.pop(0)
    if len(block1.mct_list) and len(block2.mct_list):
        pre_mct, post_mct = block1.mct_list[-1], block2.mct_list[0]
        if pre_mct.control_list == post_mct.control_list and pre_mct.target_bit == post_mct.target_bit:
            block1.mct_list.pop(-1)
            block2.mct_list.pop(0)
            new_mct_list = pre_mct.merge_mct(post_mct)
            block1.mct_list += new_mct_list
    return BLOCK(block1.mct_list + block2.mct_list)

def merge_four_minterm(num1: int, num2: int, num3: int, num4: int,dimension=4) -> tuple:
    if num1^num2^num3^num4 == 0:
        return [merge_parallelogram(num1,num2,num3,num4,dimension)]
    min_xor_pair, remaining_values = min_xor_value_and_remaining(num1, num2, num3, num4)
    xor_value = min_xor_pair[0] ^ min_xor_pair[1]
    new_value = remaining_values[0] ^ xor_value
    block1 = merge_tow_minterm(remaining_values[1], new_value,dimension)
    block2 = merge_parallelogram(*min_xor_pair, remaining_values[0], new_value,dimension)
    return block1, block2

def find_xor_zero_values(input_list: list) -> tuple:
    for combo in combinations(input_list, 4):
        xor_result = combo[0] ^ combo[1] ^ combo[2] ^ combo[3]
        if xor_result == 0:
            remaining_values = [value for value in input_list if value not in combo]
            return combo, remaining_values
    return None, None

def sysnthesis_4bit_djbox(id: list) -> CIRCUIT:
    return_block_list = []
    combo, remaining_values = find_xor_zero_values(id)
    return_block_list.append(merge_parallelogram(*combo))
    if remaining_values[0] ^ remaining_values[1] ^ remaining_values[2] ^ remaining_values[3] == 0:
        return_block_list.append(merge_parallelogram(*remaining_values))
    else:
        return_block_list.extend(merge_four_minterm(*remaining_values))
    return CIRCUIT(return_block_list)

