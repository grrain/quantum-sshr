import numpy as np
import re

file_name  = '6-ilp.txt'

data = np.loadtxt(file_name,usecols=(0, 1, 2, 3))

print(data)
column_sums = np.sum(data, axis=0)
print("column_sums:", column_sums)

num_vars = int(re.search(r'\d+', file_name).group())
column_sums = [0] * (num_vars+1) + [0.0]

with open(file_name, 'r') as file:
    for line in file:
        line = line.strip().split()[:4]
        row_data = list(map(float, line))
        row_data = [int(i) for i in row_data]
        for i in range(len(row_data)):
            column_sums[i] += row_data[i]
print("column_sums:", column_sums)