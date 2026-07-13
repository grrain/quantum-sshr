The data are organized in the following order: **X, CNOT, Toffoli, ancillary**.

`data.py` computes the totals in the order listed above.

`decompose` computes the gate counts after decomposition. The output order is: **T, single-gate, CNOT, ancilla**.

* **n = 3**: All 3-bit Boolean functions, **256** in total.
* **n = 4**: All 4-bit Boolean functions, **222** in total.
* **n = 5**: **1,000 balanced** functions and **1,000 arbitrary** functions, **2,000** in total.
* **n = 6**: **1,000 balanced** functions and **1,000 arbitrary** functions, **2,000** in total.
