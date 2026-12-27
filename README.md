# Improvement of "The impact of artificial intelligence on output and inflation" (Aldasoro, Doerr, Gambacorta and Rees)

BIS Working Paper 1179, April 2024. The authors' replication deposit of September 2026 is for a 2026 version of the paper.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors' model
code needs MATLAB and its Optimization Toolbox, which are licensed. Here their files run unchanged in GNU Octave, a free program,
with three small stand-ins for MATLAB functions that Octave lacks, a driver, and a script that compares the result with the
authors' own Figure 5(a) and Tables 5 and 7. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper** (April 2024): https://www.bis.org/publ/work1179.htm. No 2026 text was found (section 2 of the report).
- **The authors' replication deposit** (public, CC BY 4.0): Mendeley Data, https://data.mendeley.com/datasets/rfxjznyt3h/1
  (DOI 10.17632/rfxjznyt3h.1), published 8 September 2026. It holds the model code (folder `DSGE_Model`), its processed inputs,
  the authors' figures and tables, and the code for the AI exposure index. `improved/inputs/SOURCES.tsv` gives the sha256 of the
  zip and of each file used.

## Running

GNU Octave 10.3 (with `conda`, the command is `conda run -n octave octave-cli`; another command can be given in the variable
`OCTAVE_CMD`) and Python 3. From `improved/`, with the deposit unzipped so that `<folder>/AI_output_inflation/DSGE_Model` exists:

    python3 code/run_all.py <folder>                 # the authors' main script in Octave, about 2 hours, then the comparison
    python3 code/run_all.py <folder> --with-b --with-t1   # also the 1.5 percent run and the no-shock test, about 40 minutes each
    python3 code/run_all.py <folder> --skip-run      # only the comparison of the files already in out/

The results are in `out/checks.txt` and `out/fig5a_compare.csv`; the choices in `out/choices.tsv`.
