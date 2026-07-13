The order is: **X, CX, CCX, ...**

`data.py` computes the cumulative sum following the order above.

`decompose` computes the decomposition results. The output order is:
**T, single_gate, CNOT, ancillary**.

* **n = 3**: All 3-bit Boolean functions, **256** in total.
* **n = 4**: All 4-bit Boolean functions, **222** in total.
* **n = 5**: **1,000 balanced** functions and **1,000 arbitrary** functions, **2,000** in total.
* **n = 6**: **1,000 balanced** functions and **1,000 arbitrary** functions, **2,000** in total.
