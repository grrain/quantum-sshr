n = 3
file1 = f'n={n}_all_parallel.txt'
file2 = f'new={n}_all_parallel.txt'

with open(file1,mode='r')as f1:
    with open(file2,mode='r') as f2:
        lines1 = f1.readlines()
        lines2 = f2.readlines()
        assert(len(lines1) == len(lines2))
        l = len(lines1)
        for i in range(l):
            if lines1[i] != lines2[i]:
                print(lines1[i])
                print(lines2[i])
                break