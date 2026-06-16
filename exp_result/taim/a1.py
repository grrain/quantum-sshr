import ast
import sys

sys.path.append('/home/zqq/workspace/iccad')
from mylib.package.functional import cirq_to_truth_table, string2list, synthesize_hypercube,get_cost
from mylib.package.optimal_functions import merge_tow_minterm
from mylib.package.functional import term2MCT
import mylib
from mylib.package.functional import int_to_binary, synthesize_hypercube,get_cost
from mylib.package.optimal_functions import merge_tow_minterm
from mylib.package.functional import term2MCT,add_lists_inplace
from mylib.package.z import f2
import numpy as np
from itertools import zip_longest

# 原始数据字符串
data = "236.0 58.0 5.0 [{16, 59}, {53, 4, 5, 52}, {32, 42, 52, 62}, {62, 61, 53, 54}] 120.21072840690613"
n = 6
file_name1 = f'n={n}.txt'
file_name2 = f'a2.log'
with open(file_name2,mode='w') as w:
    with open(file_name1) as f:
        lines = f.readlines()[:1000]
        for line in lines:
            data = line.strip()

            # 提取列表部分
            # 假设列表部分总是从第一个 "{" 开始，到最后一个 "}" 结束
            start_index = data.find('[')
            end_index = data.rfind(']') + 1  # 包括 "]"
            list_part = data[start_index:end_index]

            # 使用 ast.literal_eval 安全地解析列表部分
            parsed_list = ast.literal_eval(list_part)
            print(f'解析的列表:{parsed_list}')
            # 你可以按需求解析其他部分数据，假设这些数字部分用空格分开
            other_data = data[:start_index].split()

            # 将其他部分转换为合适的类型（例如，浮动数值）
            parsed_numbers = [float(i) for i in other_data]

            # 打印结果
            print("解析的数字部分:", parsed_numbers)
            print("解析的列表部分:", parsed_list)
            total_cost = [0]*(n+1)
            for p in parsed_list:
                print(p)
                qc_cost = f2(list(p),n)
                add_lists_inplace(total_cost,qc_cost)
                print(f'total_cost为:{total_cost}')
            w.write(' '.join(map(str,total_cost)))
            w.write('\n')