import ctypes
from .functional import string2list,list2string
lib = ctypes.CDLL("/home/zqq/workspace/q_lib/package/liball_lib.so")

def esop(truth_table:str,numvars:int):
    id = string2list(truth_table)
    python_string = list2string(id,numvars)
    c_string = ctypes.c_char_p(python_string.encode())
    lib.esop.restype = ctypes.POINTER(ctypes.c_int)

    size = numvars
    arr_ptr = lib.esop(c_string,ctypes.c_int(numvars))
    arr = [arr_ptr[i] for i in range(size+1)]
    lib.free(arr_ptr)
    return arr

def esop_run_time(truth_table:str):
    python_string = truth_table
    c_string = ctypes.c_char_p(python_string.encode())
    lib.esop_run_time(c_string)
