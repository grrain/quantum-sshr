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

data = "236.0 58.0 5.0 [{16, 59}, {53, 4, 5, 52}, {32, 42, 52, 62}, {62, 61, 53, 54}] 120.21072840690613"
n = 6
file_name1 = f'n={n}.txt'
file_name2 = f'a2.log'
with open(file_name2,mode='w') as w:
    with open(file_name1) as f:
        lines = f.readlines()[:1000]
        for line in lines:
            data = line.strip()

            start_index = data.find('[')
            end_index = data.rfind(']') + 1
            list_part = data[start_index:end_index]

            parsed_list = ast.literal_eval(list_part)
            print(f'parsed_list:{parsed_list}')

            other_data = data[:start_index].split()

            parsed_numbers = [float(i) for i in other_data]

 
            print("parsed_numbers:", parsed_numbers)
            print("parsed_list:", parsed_list)
            total_cost = [0]*(n+1)
            for p in parsed_list:
                print(p)
                qc_cost = f2(list(p),n)
                add_lists_inplace(total_cost,qc_cost)
                print(f'total_cost为:{total_cost}')
            w.write(' '.join(map(str,total_cost)))
            w.write('\n')