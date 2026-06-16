from itertools import combinations, zip_longest
import cirq
from .circuit import *
import random
import math
from .optimal_functions import *
from .esop import *
from .functional import *



def cmp(ce,fe)->bool:
    if ce[0]<fe[0]:return True
    if ce[0]>fe[0]:return False
    if ce[1]>fe[1]:return True
    if ce[1]<fe[1]:return False
    if ce[2]<fe[2]:return True
    if ce[2]>fe[2]:return False
    return True


def f2(minterms:list,dimension:int):
    assert(dimension<=6)
    sigle_gate_cost = [1,0,9,22,44,60,76]
    cnot_cost = [0,1,6,14,10,14,18]
    ancillary_cost = [0,0,0,1,1,2,2]
    tt = list2string(minterms,dimension)
    esop_mct_cost = esop(tt,dimension=dimension)
    esop_cnot_cost = sum([a * b for a, b in zip_longest(esop_mct_cost, cnot_cost, fillvalue=0)])
    esop_single_cost = sum([a * b for a, b in zip_longest(esop_mct_cost, cnot_cost, fillvalue=0)])
    esop_ancillary_cost = sum([a * b for a, b in zip_longest(esop_mct_cost, cnot_cost, fillvalue=0)])
    ce = [esop_cnot_cost,esop_single_cost,esop_ancillary_cost]


    qc = f1(minterms,dimension)
    f1_mct_cost = get_cost(qc,dimension)
    f1_cnot_cost = sum([a * b for a, b in zip_longest(f1_mct_cost, cnot_cost, fillvalue=0)])
    f1_single_cost = sum([a * b for a, b in zip_longest(f1_mct_cost, cnot_cost, fillvalue=0)])
    f1_ancillary_cost = sum([a * b for a, b in zip_longest(f1_mct_cost, cnot_cost, fillvalue=0)])
    fe = [f1_cnot_cost,f1_single_cost,f1_ancillary_cost]

    return esop_mct_cost if cmp(ce,fe) else f1_mct_cost