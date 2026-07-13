from itertools import zip_longest


t_cost = [0, 0, 7, 16, 24, 32, 40, 48, 56]
n = 7
file_name = f'n={n}.txt'

with open(file_name, "r") as file:
    lines = file.readlines()

column_sums = [0] * (n + 1)

for line in lines:

    numbers = list(map(int, line.strip().split()))
    

    for i in range(min(len(numbers), n + 1)):
        column_sums[i] += numbers[i]

print("column_sums:", column_sums)

weighted_sum = [column_sums[i] * t_cost[i] if i < len(t_cost) else 0 
               for i in range(len(column_sums))]
z = sum([a * b for a, b in zip_longest(column_sums, t_cost, fillvalue=0)])

total_weighted_sum = sum(weighted_sum)

print("weighted_sum:", weighted_sum)
print("total_weighted_sum:", total_weighted_sum)
print("z:", z)