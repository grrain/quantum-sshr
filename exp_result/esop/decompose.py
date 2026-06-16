import numpy as np
import re
from itertools import zip_longest


file_name  = 'n=6.txt'
sigle_gate_cost = [1,0,9,22,44,60,76]
cnot_cost = [0,1,6,14,10,14,18]
ancillary_cost = [0,0,0,1,1,2,2]
t_cost = [0,0,7,16,24,32,40,48,56]

esop_data = []


with open(file_name,'r') as f1:
    lines = f1.readlines()
    lines = [line.strip().split() for line in lines]
    for line in lines:
        qc_cost = [int(i) for i in line]
        # print(qc_cost)
        sigle_gate_num = sum([a * b for a, b in zip_longest(qc_cost, sigle_gate_cost, fillvalue=0)])
        cnot_num = sum([a * b for a, b in zip_longest(qc_cost, cnot_cost, fillvalue=0)])
        ancillary_num = sum([a * b for a, b in zip_longest(qc_cost, ancillary_cost, fillvalue=0)])
        t_num = sum([a * b for a, b in zip_longest(qc_cost, t_cost, fillvalue=0)])
        esop_data.append([t_num,sigle_gate_num,cnot_num,ancillary_num])
        # print(t_num,sigle_gate_num,cnot_num,ancillary_num)

esop_all = [0,0,0,0]
##############
for i in range(len(esop_data)):
    esop_all[0] += esop_data[i][0]
    esop_all[1] += esop_data[i][1]
    esop_all[2] += esop_data[i][2]
    esop_all[3] += esop_data[i][3]

print('T,sigle_gate,CNOT,ancillary的数量为')
print(esop_all)