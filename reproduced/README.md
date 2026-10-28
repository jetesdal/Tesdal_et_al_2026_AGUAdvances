# Generated reproduction outputs

`dataset/scripts/run_reproduction.py` writes notebook products here. Each
notebook receives a separate subdirectory, and executed notebooks retain inline
outputs. The deterministic table comparison is written under `tables/verified/`
and the aggregate status is `REPRODUCTION_REPORT.json`.

Bulk generated contents are local build products and are ignored. The compact
`REPRODUCTION_REPORT.json` and deterministic table comparison references are
retained as release evidence.

The current paper-only verification is recorded in
[paper_only/REPRODUCTION_REPORT.json](paper_only/REPRODUCTION_REPORT.json).
It covers all publication figures and the numerical checks for Tables 1, 2, and S6.
