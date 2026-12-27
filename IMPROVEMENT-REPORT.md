# Improvement report: the impact of AI on output and inflation, model run in free software

| | |
|---|---|
| Study | The impact of artificial intelligence on output and inflation |
| Authors | Iñaki Aldasoro, Sebastian Doerr, Leonardo Gambacorta and Daniel Rees, 2024 (deposit of 2026) |
| Version used | BIS Working Paper 1179, April 2024 (https://www.bis.org/publ/work1179.htm), and the authors' replication deposit of September 2026 (https://data.mendeley.com/datasets/rfxjznyt3h/1, DOI 10.17632/rfxjznyt3h.1), which is for a 2026 version of the paper |
| Census score before | 4 of 7: licensed software (MATLAB with its Optimization Toolbox) |
| Census score after | 6 of 7, with the authors' deposit of 2026 as the target (the project lead's ruling of 26 December 2026): the authors' model runs unchanged in GNU Octave on their posted processed inputs and matches their own Figure 5(a) of the deposit at years 10 and 15. Mark: three secondary checks missed their tight rules by small amounts (section 4) |
| Date | 26 December 2026 |
| Done by | Claude Opus 5.5 (claude-opus-5-5), under the census project's improvement protocol |
| Cost | 12.44 dollars at API list prices: 5.62 for the searches, the code and its checks and 6.82 for the second check and this repository |

## 1. Summary
The authors' model code needed MATLAB and its Optimization Toolbox, which are licensed. This improvement runs their files unchanged in GNU Octave, a free program, with three small stand-ins for MATLAB functions that Octave lacks. The unanticipated GDP path matches the authors' own Figure 5(a) of the deposit at year 10 (7.385 against 7.384 percent) and year 15 (8.134 against 8.133), but the deposit's version of the model gives a much smaller effect than the April 2024 paper prints (about 7.4 percent at year 10, not "almost 30"). The posted 2026 model no longer gives the 2024 paper's headline: with the 2024 shock of 1.5 percent a year it gives 23.07 percent at year 10, against "almost 30" in the 2024 text. The score of 6 of 7 rests on the deposit of 2026, which is now the target.

## 2. What the authors published
The deposit at Mendeley Data (published 8 September 2026, titled "Replication files for Aldasoro, Doerr, Gambacorta and Rees (2026)") holds MATLAB code for the model, its processed inputs (a table of AI productivity factors by industry, input-output and employment tables), the authors' own figures as EPS and PDF files, Tables 5 to 7 as CSV files, a saved calibration file, and Stata code with raw files for the AI exposure index. The table of productivity factors equals the exposure index times a constant; no posted code makes that step, and the model does not read the index. Searched on 26 December 2026 for the 2026 text: the BIS page of the working paper (still April 2024 only), two web searches, the DataCite record of the deposit, and BIS Bulletin 130. No 2026 text was found.

## 3. What was improved
A driver runs the authors' main simulation script unchanged in GNU Octave 10.3 (folder `code/`). Three stand-ins replace MATLAB functions that Octave lacks (folder `code/standins/`): `optimoptions` (returns Octave's own solver settings), `contains` (a substring test) and `readtable` (reads the numeric CSV of productivity factors). A second driver, our own code, repeats the steps of the authors' 1.5 percent a year unanticipated scenario (scenario 4 of their robustness script) with their unchanged model files, to compare with the 2024 text. Their robustness script itself was not run: it runs twelve scenarios, about eight hours in Octave. A script reads the authors' Figure 5(a) lines as numbers from their EPS file and writes every comparison to `out/checks.txt`.

## 4. How it was checked
- Main number, deposit version: unanticipated GDP against the authors' Figure 5(a) line, year 10: 7.3848 against 7.3844 percent, passed; year 15: 8.1337 against 8.1332, passed.
- Secondary miss 1. Whole path, quarters 1 to 60, at most 0.05 percentage point apart: failed. The largest gap is 0.066 point at quarter 19 (2.1 percent of the value there). The gap is 0.0005 point by year 10.
- Long-run GDP: 9.4312 against the authors' Table 5 value of 9.4308, passed. Largest unanticipated GDP over 50 years: 8.9822 against 8.9818, passed.
- Secondary miss 2. Calibration against the authors' saved file: largest relative gap 0.00024, failed the rule of 0.0001.
- Anticipated line of Figure 5(a), year 10: 6.4231 against 6.4162, passed; whole path 0.0516 point at most, failed the 0.05 rule narrowly.
- Tests that must fail: the anticipated path against the unanticipated line fails (gap 1.16 point), as it must. Secondary miss 3: a run with no AI shock stays at zero to 0.00001 percent; this missed its own rule of 0.000001.
- The 2024 numbers: our run of the authors' model at their 1.5 percent setting gives 23.07 at year 10 (text: "almost 30"), 25.44 at year 15 (about 31 read off the 2024 figure) and 29.61 in the long run (text: "around 35"). Failed. Its long run equals the authors' own Table 7 value for that setting (29.6109), passed. The deposit holds no path of that run to compare quarter by quarter.
- Cause of the three secondary misses (a diagnostic of the second check, not part of the rules). Octave's fsolve stops when the size of the residual is below its tolerance times the number of unknowns times the size of the solution, and it caps function evaluations at 100 per unknown unless told otherwise. That is looser than MATLAB's fsolve. The authors' own settings for the cap (1,000,000) and the algorithm are field names that Octave's fsolve does not read. A run with tighter settings in the stand-in (1e-12 on the function and the step, 1,000,000 evaluations) brings all three into line: the whole path is within 0.00003 point of the authors' line, the calibration within 0.000015 relative, and the long run gives 9.430834, the authors' Table 5 value to six digits. The no-shock test was not repeated with these settings. The rules were not changed, and the filed numbers use Octave's defaults as the frozen note says.
- A run from a clean copy gave the same files, byte for byte, for the main run and the 1.5 percent run. Its no-shock test did not finish; the no-shock numbers come from the first run.
- Second check, by a new agent: its own stand-ins and driver, and its own reading of the EPS file (axis fitted from the tick labels), gave the same path to every digit written, 200 quarters. The authors' files in the run copy equal the deposit, apart from the calibration file that the authors' setup script writes again. Two planted errors in a copy of the comparison step (a value at year 10 raised by 0.4 point; the two colours of the figure swapped) were caught.

## 5. What it does not do
It does not rebuild the AI exposure index, which needs Stata, nor the step from the index to the productivity factors. It does not reproduce the April 2024 figures: the deposit's model, at its own 1.5 percent scenario, stays below the 2024 printed numbers. It does not run the authors' graph scripts or their printed tables, which use MATLAB graphics and table functions.

## 6. Choices the paper does not state
- Version: the deposit's own Figure 5(a) is the target (the project lead's ruling); the 2024 numbers are a second check. The posted code is the 2026 version.
- The 1.5 percent run: our own code repeats the steps of the authors' scenario 4 of their robustness script, with their unchanged model files, instead of running that script (twelve scenarios).
- Solver: Octave's fsolve with its default settings (1e-6 on the function and the step, 400 iterations) in place of MATLAB's fsolve. The numbers are the same as MATLAB's defaults, but Octave's stopping test is looser and its cap on evaluations is 100 per unknown; the authors' cap of 1,000,000 is not read. This explains the three secondary misses (section 4).
- Details in `out/choices.tsv`.

## 7. How to get the data
The authors' deposit at Mendeley Data (link above), free under CC BY 4.0. Unzip it and give its folder to the script. The repository holds no data.

## 8. How to run it
From the folder `improved/`, with GNU Octave 10.3 and Python 3: `python3 code/run_all.py <folder holding AI_output_inflation>`. The main run takes about 2 hours; add `--with-b` for the 1.5 percent run and `--with-t1` for the no-shock test, about 40 minutes each. `python3 code/run_all.py <folder> --skip-run` only compares the files already in `out/` with the authors' figure and tables, in a second.

## 9. Files
`code/` (driver, second driver for the 1.5 percent run and the no-shock test, stand-ins, comparison script); `out/checks.txt`, `out/choices.tsv`, `out/fig5a_compare.csv` (our path and the authors' line, quarter by quarter); our run's outputs in `out/` (`fig5a_main.csv`, `main_scalars.csv`, `ss_params_compare.txt`, `large_unanticipated.csv`, `large_scalars.csv`, `zero_unanticipated.csv`, `zero_scalars.csv`); `log/frozen.txt` (the choices and rules written before the first run).
