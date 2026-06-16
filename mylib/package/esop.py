'''c++的esop''''''默认4bit'''

import ctypes
from .functional import string2list,list2string
from .circuit import *
lib = ctypes.CDLL("/home/zqq/workspace/iccad/mylib/package/liball_lib.so")


def esop(truth_table:str,dimension:int):
    
    id = string2list(truth_table)
    python_string = list2string(id,dimension);
    # 转为c类型
    c_string = ctypes.c_char_p(python_string.encode())
    #设置lib.esop返回的类型为指针
    lib.esop.restype = ctypes.POINTER(ctypes.c_int)

    size = dimension
    arr_ptr = lib.esop(c_string,ctypes.c_int(dimension))
    #生成返回的esop数组,即每种类型门的数量
    arr = [arr_ptr[i] for i in range(size+1)]
    lib.free(arr_ptr)
    return arr


def esop_run_time(truth_table:str):
    python_string = truth_table;
    # 转为c类型
    c_string = ctypes.c_char_p(python_string.encode())
    lib.esop_run_time(c_string)
