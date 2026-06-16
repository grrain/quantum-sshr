import numpy as np
import re

file_name  = '6-ilp.txt'
# 读取文件为NumPy数组（自动按列处理）
data = np.loadtxt(file_name,usecols=(0, 1, 2, 3))#[:1000]
# 计算各列的和（axis=0表示按列求和）
print(data)
column_sums = np.sum(data, axis=0)
print("各列的和:", column_sums)

# 提取n的数量，初始化一个列表存储各列的和
num_vars = int(re.search(r'\d+', file_name).group())
column_sums = [0] * (num_vars+1) + [0.0]

with open(file_name, 'r') as file:
    for line in file:
        # 分割每行数据为列表，并转换为浮点数
        line = line.strip().split()[:4]
        # row_data = list(map(float, line.strip().split()))
        row_data = list(map(float, line))
        row_data = [int(i) for i in row_data]
        for i in range(len(row_data)):
            column_sums[i] += row_data[i]
print("各列的和:", column_sums)