import numpy as np
import re

file_name  = 'n=3.txt'
# 读取文件为NumPy数组（自动按列处理）
data = np.loadtxt(file_name)

# 计算各列的和（axis=0表示按列求和）
column_sums = np.sum(data, axis=0)

print("各列的和:", column_sums)

# 固定4个对应X，CNOT，Toffoli，Ancillary
num_vars = int(re.search(r'\d+', file_name).group())
column_sums = [0] * 4

with open(file_name, 'r') as file:
    for line in file:
        # 分割每行数据为列表，并转换为浮点数
        row_data = list(map(float, line.strip().split()))
        row_data = [int(i) for i in row_data]
        for i in range(len(row_data)):
            column_sums[i] += row_data[i]

print("各列的和:", column_sums)