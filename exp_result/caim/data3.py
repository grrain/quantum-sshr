from itertools import zip_longest


t_cost = [0, 0, 7, 16, 24, 32, 40, 48, 56]
n = 7
file_name = f'n={n}.txt'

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
weighted_sum = [column_sums[i] * t_cost[i] if i < len(t_cost) else 0 
               for i in range(len(column_sums))]
z = sum([a * b for a, b in zip_longest(column_sums, t_cost, fillvalue=0)])
# 计算加权总和
total_weighted_sum = sum(weighted_sum)

print("加权列值:", weighted_sum)
print("加权总和:", total_weighted_sum)
print("加权总和:", z)