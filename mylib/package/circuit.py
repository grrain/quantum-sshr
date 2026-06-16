import cirq
from .functional import *


class MCT:
    # 多控门类
    def __init__(self, control_list: list, target_bit: int, control_signal: list):
        """
        :param control_list:控制比特的列表 
        :param target_bit: 目标比特
        :param control_signal: 控制比特的控制信号列表
        """
        assert len(control_list) == len(control_signal)
        self.control_list = control_list
        self.target_bit = target_bit
        self.control_signal = control_signal
        self.control_number = len(control_list)
        self.dimension = target_bit
    def __str__(self) -> str:
        """
        :return: 用来打印MCT的字符串 前面为控制比特，->后为目标比特
        """
        ret = ""
        for idx, signal in enumerate(self.control_signal):
            if signal == 1:
                ret += str(self.control_list[idx])
            else:
                ret += "!" + str(self.control_list[idx])
        return ret + "->" + str(self.target_bit)

    def __eq__(self, other: "MCT") -> bool:
        """
        :param other: 另一个MCT门 
        :return: 两个门是否相同
        """
        return self.control_list == other.control_list and self.control_signal == other.control_signal and self.target_bit == self.target_bit

    def different_control_signal(self, other: "MCT") -> int:
        """
        :param other: 另一个MCT门
        :return: 两个MCT门的控制比特信号不同的位数
        """
        assert self.control_list == other.control_list
        assert self.target_bit == other.target_bit
        # assert len(self.control_signal) == len(other.control_signal)
        different = 0
        for i in range(len(self.control_signal)):
            different += self.control_signal[i] != other.control_signal[i]
        return different

    def sort(self) -> "MCT":
        """
        将自己的控制比特进行排序，方便观看
        :return: "MCT"
        """

        def sort_list_pairwise(list1, list2):
            # 使用zip()函数将两个列表打包成元组的列表
            zipped_lists = list(zip(list1, list2))

            # 对第一个列表进行排序
            sorted_list = sorted(zipped_lists, key=lambda x: x[0])

            # 解压缩已排序的列表
            sorted_list1, sorted_list2 = zip(*sorted_list)

            return list(sorted_list1), list(sorted_list2)

        self.control_list, self.control_signal = sort_list_pairwise(self.control_list, self.control_signal)
        return self

    def merge_mct(self, other: "MCT") -> list:
        """
        合并两个相同的MCT,返回生成的mct列表
        :param other: "MCT"
        :return: list
        """
        # 相同的门在合并的过程会出错，所以不可以合并两个相同的mct
        # 保证目标比特和控制比特相同
        assert self.control_list == other.control_list
        assert self.target_bit == other.target_bit
        mct_list = []  # 存储新生成的所有mct

        def find_equal_and_unequal_indices(list1: list, list2: list) -> tuple:
            # 返回两个列表相同元素和不同元素的下表
            equal_indices = []
            unequal_indices = []

            for i, (elem1, elem2) in enumerate(zip(list1, list2)):
                if elem1 == elem2:
                    equal_indices.append(i)
                else:
                    unequal_indices.append(i)

            return equal_indices, unequal_indices

        equal_indices, unequal_indices = find_equal_and_unequal_indices(self.control_signal, other.control_signal)

        # 生成相同的元素和不同的元素
        equal_elements, unequal_elements = [], []
        for idx in equal_indices: equal_elements.append(self.control_list[idx])
        for idx in unequal_indices: unequal_elements.append(self.control_list[idx])

        # 生成cnot门
        for i in range(1, len(unequal_elements)):
            mct_list.append(MCT([unequal_elements[0]], unequal_elements[i], [1]))

        # 生成MCT
        new_control_list, new_control_signal = [], []  # 多控门的list
        new_control_list = equal_elements + unequal_elements[1:]  # 生成控制比特序列
        for i in equal_indices: new_control_signal.append(self.control_signal[i])  # 生成控制信号序列
        for i in unequal_indices[1:]:
            signal1, signal2 = self.control_signal[unequal_indices[0]], self.control_signal[i]
            if signal1 == signal2:
                new_control_signal.append(0)
            else:
                new_control_signal.append(1)

        mct_list.append(MCT(new_control_list, self.target_bit, new_control_signal).sort())

        # 生成恢复的cnot门
        for elem in unequal_elements[-1:0:-1]:
            mct_list.append(MCT([unequal_elements[0]], elem, [1]))
        # for i in range(1, len(unequal_elements)):
        #     mct_list.append(MCT([unequal_elements[0]], unequal_elements[i], [1]))

        return mct_list

    def mct_to_cirq(self)->cirq.Circuit:
        ret_circ = cirq.Circuit()
        qubits = cirq.LineQubit.range(self.dimension+1)
        for idx,control_signal in enumerate(self.control_signal):
            if control_signal == 0:
                ret_circ.append(cirq.X(qubits[self.control_list[idx]]))
        mct_cirq = cirq.ControlledGate(sub_gate=cirq.X, num_controls=self.control_number)
        control_bits = [qubits[i] for i in self.control_list]
        target_bit = qubits[self.target_bit]
        ret_circ +=mct_cirq(*control_bits,target_bit)
        for idx,control_signal in enumerate(self.control_signal):
            if control_signal == 0:
                ret_circ.append(cirq.X(qubits[self.control_list[idx]]))
        return ret_circ

class BLOCK:
    def __init__(self, mct_list=None):
        if mct_list is None:
            mct_list = []
        self.mct_list = mct_list

        self.control_dict = {}  # 用来存放多控门的数量
        for mct in self.mct_list:
            self.control_dict[mct.control_number] = self.control_dict.get(mct.control_number, 0) + 1
            
    def append(self, mct: MCT):
        self.mct_list.append(mct)

    def __str__(self) -> str:
        ret = ""
        for mct in self.mct_list:
            ret += str(mct) + '\n'
        return ret

    def __getitem__(self, item: int) -> "MCT":
        return self.mct_list[item]

    def __len__(self) -> int:
        return len(self.mct_list)

    def pop(self, item: int):
        self.mct_list.pop(item)

    def block_to_cirq(self,dimension=4)->cirq.Circuit:
        ret_circ = cirq.Circuit()
        qubits = cirq.LineQubit.range(dimension+1)
        for mct in self:
            ret_circ += mct.mct_to_cirq()
        return ret_circ
    
class CIRCUIT():
    def __init__(self, block_list: list,dimension=4):
        if block_list is None:
            block_list = []
        self.block_list = block_list

        self.control_dict = {}  # 用来存放多控门的数量
        for block in self.block_list:
            cur_dict = block.control_dict
            for key, value in cur_dict.items():
                self.control_dict[key] = self.control_dict.get(key, 0) + value
        self.dimension = dimension

    def __len__(self) -> int:
        return len(self.block_list)

    def __getitem__(self, item) -> "BLOCK":
        return self.block_list[item]

    def __str__(self) -> str:
        ret = ""
        for block in self.block_list:
            ret += str(block) + '\n'
        return ret

    def merge_elements(self):
        """
        合并circuit中不同的block
        :return: 
        """
        have_merged_before = True
        while have_merged_before:
            have_merged_before = False
            for i in range(len(self.block_list)):
                for j in range(i + 1, len(self.block_list)):
                    block1, block2 = self.block_list[i], self.block_list[j]
                    while block1[-1] == block2[0]:
                        have_merged_before = True
                        block1.pop(-1)
                        block2.pop(0)
                    # 可能会合并mct，如果不合并则为空，否则为新生成的mct_list
                    new_mct_list = []
                    if len(block1) and len(block2) and block1[-1].control_list == block2[0].control_list and block1[
                        -1].target_bit == block2[0].target_bit:
                        have_merged_before = True
                        new_mct_list = block1[-1].merge_mct(block2[0])
                        block1.pop(-1)
                        block2.pop(0)
                    new_blcok = BLOCK(block1.mct_list + new_mct_list + block2.mct_list)

                    if have_merged_before:
                        self.block_list.pop(j)
                        self.block_list.pop(i)  # 必须从大到小pop
                        self.block_list.append(new_blcok)
                        break  # 合成过就break，等待下一步合成

        self.control_dict = {}  # 更新control_dict
        for block in self.block_list:
            cur_dict = block.control_dict
            for key, value in cur_dict.items():
                self.control_dict[key] = self.control_dict.get(key, 0) + value

    def circuit_to_cirq(self):
        ret_circ = cirq.Circuit()
        qubits = cirq.LineQubit.range(self.dimension+1)
        for block in self:
            ret_circ += block.block_to_cirq(self.dimension)
        # ret_circ.append(cirq.M(qubits[dimension]))
        return ret_circ

    # def circuit_to_binary(self)->str: 
    #     """被functional里的函数替代了"""
    #     qubits = cirq.LineQubit.range(self.dimension+1)
    #     def get_test_base():
    #         test_base = []
    #         for  i in range(2**self.dimension):
    #             block = cirq.Circuit()
    #             for idx,c in enumerate(int_to_binary(i,self.dimension)):
    #                 if c == '1':
    #                     block.append(cirq.X(qubits[idx]))
    #             test_base.append(block)
    #         return test_base
    #     test_base = get_test_base()
    #     oracle = self.circuit_to_cirq()
    #     oracle.append(cirq.M(qubits[self.dimension]))
    #     simulator = cirq.Simulator()
    #     ret_string = ''
    #     for base in test_base:
    #         circuit = base + oracle
    #         run_result = simulator.run(circuit, repetitions=1)
    #         ret_string += str(run_result)[-1]
    #     ret_string = ret_string[::-1]
    #     return ret_string
