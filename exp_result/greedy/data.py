import numpy as np
import re

file_name  = 'n=7.txt'
data = np.loadtxt(file_name)

column_sums = np.sum(data, axis=0)

print("column_sums:", column_sums)

num_vars = int(re.search(r'\d+', file_name).group())
column_sums = [0] * (num_vars+1) + [0.0]

with open(file_name, 'r') as file:
    for line in file:
        row_data = list(map(float, line.strip().split()))
        row_data = [int(i) for i in row_data[:-1]] + [row_data[-1]]
        for i in range(len(row_data)):
            column_sums[i] += row_data[i]

print("column_sums:", column_sums)