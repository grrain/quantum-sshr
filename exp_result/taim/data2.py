t_cost = [0, 0, 7, 16, 24, 32, 40, 48, 56]
t_cost = [0,0,7,16,24,32,40,48,56,64]
h_cost = [0,0,2,6,20,28,36,44,42]
sigle_gate_cost = [1,0,9,22,44,60,76,92,108,124]
cnot_cost = [0,1,6,14,10,14,18,22,26,30]
ancillary_cost = [0,0,0,1,1,2,2,3,3,4]
n = 4
file_name = f'n={n}.log'
# file_name = '/home/zqq/workspace/iccad/exp_result/caim/n=6.txt'
# file_name = 'final.txt'
with open(file_name, "r") as file:
    lines = file.readlines()

# 初始化列总和为n+1列，全部设为0
column_sums = [0] * (n + 1)

for line in lines:
    # 去除换行符并按空格分割成数字列表
    numbers = list(map(int, line.strip().split()))
    
    # 累加到各列，但不超过n+1列
    for i in range(min(len(numbers), n + 1)):
        column_sums[i] += numbers[i]

print("列总和:", column_sums)

# 计算加权和（如果t_cost不够长，则按0计算）
weighted_sum = [column_sums[i] * cnot_cost[i] if i < len(cnot_cost) else 0 
               for i in range(len(column_sums))]

# 计算加权总和
total_weighted_sum = sum(weighted_sum)

print("加权列值:", weighted_sum)
print("加权总和:", total_weighted_sum)