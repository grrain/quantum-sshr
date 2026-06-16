import numpy as np
import re
from itertools import zip_longest


file_name  = 'n=6.txt'
t_cost = [0,0,7,16,24,32,40,48,56,64]
h_cost = [0,0,2,6,20,28,36,44,42]
sigle_gate_cost = [1,0,9,22,44,60,76,92,108,124]
cnot_cost = [0,1,6,14,10,14,18,22,26,30]
ancillary_cost = [0,0,0,1,1,2,2,3,3,4]

greedy_data = []


with open(file_name,'r') as f1:
    lines = f1.readlines()
    lines = [line.strip().split() for line in lines]
    for line in lines:
        qc_cost = [int(num) for num in line[:-1]]
        # print(qc_cost)
        sigle_gate_num = sum([a * b for a, b in zip_longest(qc_cost, sigle_gate_cost, fillvalue=0)])
        cnot_num = sum([a * b for a, b in zip_longest(qc_cost, cnot_cost, fillvalue=0)])
        ancillary_num = sum([a * b for a, b in zip_longest(qc_cost, ancillary_cost, fillvalue=0)])
        t_num = sum([a * b for a, b in zip_longest(qc_cost, t_cost, fillvalue=0)])
        greedy_data.append([t_num,sigle_gate_num,cnot_num,ancillary_num])
        # print(t_num,sigle_gate_num,cnot_num,ancillary_num)

greedy_all = [0,0,0,0]
##############
for i in range(len(greedy_data)):
    greedy_all[0] += greedy_data[i][0]
    greedy_all[1] += greedy_data[i][1]
    greedy_all[2] += greedy_data[i][2]
    greedy_all[3] += greedy_data[i][3]

print('T,sigle_gate,CNOT,ancillary的数量为')
print(greedy_all)