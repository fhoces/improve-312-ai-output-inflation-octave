# Code and outputs of the improvement

The report of the improvement is [`../IMPROVEMENT-REPORT.md`](../IMPROVEMENT-REPORT.md). How to run it is in [`../README.md`](../README.md).

- `code/run_all.py`: copies the authors' `DSGE_Model` folder to `out/work/`, runs their main script there unchanged in Octave, and compares.
- `code/driver.m`: runs the authors' `US_AI_Simulation_main.m` and writes the Figure 5(a) series to `out/fig5a_main.csv`.
- `code/driver_b.m`: our own code for the 1.5 percent a year run (steps of the authors' scenario 4) and the no-shock test.
- `code/standins/`: `optimoptions`, `contains` and `readtable`, written for this improvement.
- `inputs/SOURCES.tsv`: the deposit's address and the sha256 of each file used. Put the unzipped deposit in a folder of your choice.
- `log/frozen.txt`: the target, rules and choices written before the first run.
