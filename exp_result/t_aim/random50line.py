import random
# 随机选50行
# 输入文件路径和输出文件路径
input_file_path = '/home/zq/workspace/benchmark/general/4_npn.txt'
output_file_path = '/home/zq/workspace/benchmark/general/4_part.txt'

# 读取文件中的所有行
with open(input_file_path, 'r', encoding='utf-8') as file:
    lines = file.readlines()

# 随机选择50行，如果文件的行数不足50行，则选择所有行
random_lines = random.sample(lines, min(50, len(lines)))

# 将随机选择的行写入新文件
with open(output_file_path, 'w', encoding='utf-8') as output_file:
    for line in random_lines:
        output_file.write(line)

print(f"已将随机选择的行写入文件：{output_file_path}")
