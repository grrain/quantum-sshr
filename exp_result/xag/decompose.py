import numpy as np
import re
from itertools import zip_longest


file_name  = 'n=6.txt'
sigle_gate_cost = [1,0,9,22,44,60,76,92,108,124]
cnot_cost = [0,1,6,14,10,14,18,22,26,30]
ancillary_cost = [0,0,0,1,1,2,2,3,3,4]
t_cost = [0,0,7,16,24,32,40,48,56,64]

xag_data = []


with open(file_name,'r') as f2:
    lines = f2.readlines()
    lines = [line.strip().split() for line in lines][1:]
    for line in lines:
        line = [int(i) for i in line]
        qc_cost = line[:-1]
        ancillary_qubits = line[-1]
        # print(qc_cost,ancillary_qubits)
        sigle_gate_num = sum([a * b for a, b in zip_longest(qc_cost, sigle_gate_cost, fillvalue=0)])
        cnot_num = sum([a * b for a, b in zip_longest(qc_cost, cnot_cost, fillvalue=0)])
        t_num = qc_cost[-1] * 4 # 根据他们论文代价计算的T
        xag_data.append([t_num,sigle_gate_num,cnot_num,ancillary_qubits])

xag_all = [0,0,0,0]
##############
for i in range(len(xag_data)):
    xag_all[0] += xag_data[i][0]
    xag_all[1] += xag_data[i][1]
    xag_all[2] += xag_data[i][2]
    xag_all[3] += xag_data[i][3]
# xag_all[-1] = 
print('T,single-gate,CNOT,ancilla的数量为')
print(xag_all)