t_cost = [0,0,7,16,24,32,40,48,56,64]
h_cost = [0,0,2,6,20,28,36,44,42]
sigle_gate_cost = [1,0,9,22,44,60,76,92,108,124]
cnot_cost = [0,1,6,14,10,14,18,22,26,30]
ancillary_cost = [0,0,0,1,1,2,2,3,3,4]
n = 6
file_name = f'n={n}.txt'

with open(file_name, "r") as file:
    lines = file.readlines()[:1000]

column_sums = [0] * (n + 1)

for line in lines:
    numbers = list(map(int, line.strip().split()))

    for i in range(min(len(numbers), n + 1)):
        column_sums[i] += numbers[i]

print("column_sums:", column_sums)

weighted_sum = [column_sums[i] * t_cost[i] if i < len(t_cost) else 0 
               for i in range(len(column_sums))]

total_weighted_sum = sum(weighted_sum)

print("weighted_sum:", weighted_sum)
print("total_weighted_sum:", total_weighted_sum)