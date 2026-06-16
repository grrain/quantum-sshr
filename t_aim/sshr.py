# 初始化两个字典
dict1 = {}  # t
dict2 = {}  # 单比特门
dict3 = {}  # CNOT
dict4 = {} # 辅助比特


dim = 6
file_name = f'n={dim}_all_parallel.txt'
fin = '/home/zqq/workspace/benchmark/general/4_npn.txt'
fin = '/home/zqq/workspace/benchmark/general/3_all.txt'
fin = '/home/zqq/workspace/benchmark/general/6_exp.txt'
fout = '6-ilp.txt'
# 打开文件并逐行读取

nested_dict = {}
with open(file_name, 'r') as file:
    for line in file:
        # 移除行末的换行符和多余的空白字符
        line = line.strip()
        
        # 按空格分割，list_part 是逗号分割的列表部分，num1 和 num2 是两个数字
        # t,single,cnot,ancillary
        list_part, num1, num2, num3, num4 = line.split()

        # 将 list_part 按逗号分割并转为整数列表
        list_part = tuple(int(x) for x in list_part.split(','))  # 使用元组代替列表，作为字典的键
        
        # 将 num1 和 num2 转换为整数
        num1 = int(num1)
        num2 = int(num2)
        num3 = int(num3)
        num4 = int(num4)
        # 构建第一个字典：集合 作为值
        nested_dict[len(nested_dict)] = set(list_part)
        dict1[len(dict1)] = num1
        dict2[len(dict2)] = num2
        dict3[len(dict3)] = num3
        dict4[len(dict4)] = num4
        # dict1[list_part] = num1
        # dict2[list_part] = num2

import pulp
import math
# 定义求解函数

def solve_problem(A:set,U:set,cost_dict = {16:0,8:1,4:7,2:14,1:21}):
    '''
    A :全集
    U :on set
    cost_dict :根据覆盖元素个数给cost
    '''
    # 定义全集 A 和子集 S
    # A = {i for i in range(16)}  # 全集，所有元素
    # U = {1, 2, 3, 4, 5, 7 ,9}  # 需要被奇数次覆盖的元素集合
    subsets = {}
    t_costs = {}
    sigle_gate_costs = {}
    cnot_costs = {}
    ancillary_costs = {}
    for i in nested_dict:
        subsets[len(subsets)] = nested_dict[i]
        t_costs[len(sigle_gate_costs)] = dict1[i]
        sigle_gate_costs[len(sigle_gate_costs)] = dict2[i]
        cnot_costs[len(cnot_costs)] = dict3[i]
        ancillary_costs[len(ancillary_costs)] = dict4[i]
    print(f'超平行体有{len(subsets)}个，为{subsets}')
    print(f'超平行体sigle_gate_costs代价有{len(sigle_gate_costs)}个，为{sigle_gate_costs}')
    print(f'超平行体cnot_costs代价有{len(cnot_costs)}个，为{cnot_costs}')
    print(f'超平行体ancillary_costs代价有{len(ancillary_costs)}个，为{ancillary_costs}')

    '''开始设置问题并且求解'''
    # 创建一个最小化问题
    problem = pulp.LpProblem("Set_Cover_Problem_Odd_Even_Coverage", pulp.LpMinimize)

    # 为每个子集定义二元变量 x_j，表示是否选择该子集
    x = pulp.LpVariable.dicts("x", subsets.keys(), cat='Binary')

    # 为每个元素定义二元变量 z_i，表示该元素是否被奇数次覆盖（仅对全集中的元素定义）
    z = pulp.LpVariable.dicts("z", A, cat='Integer',lowBound=0)

    # 定义目标函数：最小化选择子集的总成本
    problem += pulp.lpSum(t_costs[j] * x[j] for j in subsets), "Minimize_Total_Cost"

    # 定义约束条件：
    # 1. 对于集合 U 中的元素，确保它们被覆盖奇数次
    for i in U:
        problem += pulp.lpSum(x[j] for j in subsets if i in subsets[j]) == 2 * z[i] + 1, f"Odd_Coverage_For_Element_{i}"

    # 2. 对于全集 A 中但不在 U 中的元素，确保它们被覆盖偶数次
    for i in A - U:
        problem += pulp.lpSum(x[j] for j in subsets if i in subsets[j]) == 2 * z[i], f"Even_Coverage_For_Element_{i}"

    print(problem)

    # 设置求解器及求解时间限制（单位为秒），例如设置为 60 秒
    # cbc_solver = pulp.PULP_CBC_CMD(timeLimit=60*10)
    cbc_solver = pulp.PULP_CBC_CMD()
    cplex_solver = pulp.CPLEX_CMD()
    gubori_solver = pulp.GUROBI()
    gubori_solver = pulp.GUROBI_CMD(path='/home/zqq/gurobi1103/linux64/bin/gurobi_cl',timeLimit=180)
    # 使用求解器求解
    problem.solve(gubori_solver)

    # # 求解问题
    # problem.solve()

    # 输出结果
    selected_sets = []
    print(f"Status: {pulp.LpStatus[problem.status]}")
    print("Selected subsets:")
    for j in subsets:
        if pulp.value(x[j]) == 1:
            selected_sets.append(subsets[j])
            print(f"Subset {j} selected, covering elements {subsets[j]} with cost {cnot_costs[j]}")

    # 输出总成本
    obj = pulp.value(problem.objective)
    final_t_cost = pulp.value(pulp.lpSum(x[j]*t_costs[j] for j in range(len(subsets))))
    final_single_gate_cost = pulp.value(pulp.lpSum(x[j]*sigle_gate_costs[j] for j in range(len(subsets))))
    final_cnot_cost = pulp.value(pulp.lpSum(x[j]*cnot_costs[j] for j in range(len(subsets))))
    final_ancillary_cost = pulp.value(pulp.lpSum(x[j]*ancillary_costs[j] for j in range(len(subsets))))
    solver_time = problem.solutionTime
    print(f"Single gate cost: {final_single_gate_cost}")
    print(f"Cnot cost: {final_cnot_cost}")
    print(f"Total time: {solver_time}")

    return selected_sets,final_t_cost,final_single_gate_cost,final_cnot_cost,final_ancillary_cost,solver_time

def str2minterm(binary_str:str):
    # 将字符串反转
    reversed_str = binary_str[::-1]

    # 初始化一个空列表存储下标
    index_set = set()

    # 遍历反转后的字符串
    for idx, char in enumerate(reversed_str):
        if char == '1':
            index_set.add(idx)
    return index_set


# line = '1100011001101100'
# A = set(range(len(line.strip())))
# print(A)
# minterms = str2minterm(line)
# print(minterms)


# 打开并逐行读取文件
with open(f'{fin}', 'r') as file:
    with open(f'{fout}', 'w') as w:
        for line in file:
            line = line.strip()
            A = set(range(len(line.strip())))
            print(A)
            minterms = str2minterm(line)
            print(minterms)
            selected_sets,final_t_cost,final_single_gate_cost,final_cnot_cost,final_ancillary_cost,solver_time = solve_problem(A,minterms)
            w.write(str(final_t_cost)+ ' ' + str(final_single_gate_cost)+ ' ' + str(final_cnot_cost) + ' '+ str(final_ancillary_cost) + ' '  + str(selected_sets) + ' ' + str(solver_time) + '\n')
            w.flush()