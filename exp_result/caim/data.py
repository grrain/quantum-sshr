import numpy as np
import re

file_name  = 'n=6.log'

data = np.loadtxt(file_name,usecols=(0, 1, 2))[:2000]

column_sums = np.sum(data, axis=0)

print("各列的和:", column_sums)


num_vars = int(re.search(r'\d+', file_name).group())
column_sums = [0] * (num_vars+1) + [0.0]
t_cost = [0,0,7,16,24,32,40,48,56,64]
h_cost = [0,0,2,6,20,28,36,44,42]
sigle_gate_cost = [1,0,9,22,44,60,76,92,108,124]
cnot_cost = [0,1,6,14,10,14,18,22,26,30]
ancillary_cost = [0,0,0,1,1,2,2,3,3,4]

with open(file_name, 'r') as file:
    for line in file:
        line = line.strip().split()[:3]
        row_data = list(map(float, line))
        row_data = [int(i) for i in row_data]
        for i in range(len(row_data)):
            column_sums[i] += row_data[i]
print("column_sums:", column_sums)