# SSHR:Spatial Structure-based Hypercube Reduction

## Description

This repository contains the implementation code, experimental data, and analysis results for the paper:

- [CNOT Oriented Synthesis for Small-Scale Boolean Functions Using Spatial Structures of Parallelotopes](https://ieeexplore.ieee.org/document/11240690)
- Authors: Qiang Zheng, Yongzhen Xu, Jiaxi Zhang, Zhaofeng Su, Shenggen Zheng
- Corresponding authors: zhangjiaxi@pku.edu.cn, zfsu@ustc.edu.cn, zhengshenggen@quantumsc.cn

The repository focuses on CNOT-oriented synthesis for small-scale Boolean functions and circuit optimization using spatial structures of parallelotopes.

## Project Structure

- `cnot_aim/`: CNOT-oriented synthesis and optimization experiments.
- `t_aim/`: T gate target optimization and T-count evaluation experiments.
- `esop_xag/`: ESOP/XAG result analysis.
- `parallel/`: parallel generation and experimental data processing scripts.
- `q_lib/`: qiskit based quantum circuit tools and utilities for Boolean function circuits.
- `mylib/`: cirq based quantum circuit tools and utilities for Boolean function circuits.
- `exp_result/`: experimental results documentation and comparison summaries.

## Main Features

- Quantum circuit synthesis and optimization for small-scale Boolean functions.
- CNOT-oriented circuit generation and comparison.
- T gate count optimization and evaluation.
- ESOP/XAG structure analysis and NPN classification results.
- Parallel experiment data generation and validation.

## Setup

To install, clone this repository and execute the following commands :
```
$ cd sshr
$ pip install -r requirements.txt
```

## Run Examples

```bash
cd sshr
python q_lib/test.py
```
This program generates random Boolean functions for testing.