## Driver for study 312. Runs one of the authors' simulation scripts, unchanged, in a working copy,
## then writes the series we compare to CSV files.
## Usage: octave-cli driver.m <working DSGE_Model folder> <out folder> main [authors' steady_state_results.mat]
1;
function driver ()
  args = argv ();
  workdir = args{1}; outdir = args{2}; which_run = args{3};
  here = fileparts (mfilename ("fullpath"));
  addpath (fullfile (here, "standins"));
  simdir = fullfile (workdir, "Simulation");
  script = fullfile (simdir, "US_AI_Simulation_main.m");
  matfile = fullfile (simdir, "results_simulation_main.mat");
  t0 = time ();
  msg = run_script (script);
  printf ("DRIVER: script ended after %.0f seconds; error message (if any): %s\n", time () - t0, msg);
  if (! exist (matfile, "file"))
    error ("DRIVER: %s was not written; the run did not reach its save step", matfile);
  endif
  R = load (matfile);
  if (true)
    v = R.SET.variable;
    q = (1:columns (R.results.scn2.y))';
    unant = 100 * (R.results.scn2.out.gdp(:) - 1);
    ant = 100 * (R.results.scn1.out.gdp(:) - 1);
    yva2 = 100 * R.results.scn2.y(v.y_va, :)';
    M = [q, unant, ant, yva2];
    fid = fopen (fullfile (outdir, "fig5a_main.csv"), "w");
    fprintf (fid, "quarter,unanticipated_gdp_pct,anticipated_gdp_pct,unanticipated_y_va_logpct\n");
    fprintf (fid, "%d,%.10f,%.10f,%.10f\n", M');
    fclose (fid);
    fid = fopen (fullfile (outdir, "main_scalars.csv"), "w");
    fprintf (fid, "name,value\n");
    fprintf (fid, "final_ss_gdp_pct,%.12f\n", 100 * (R.ss_final.y_va / R.ss_init.y_va - 1));
    fprintf (fid, "unanticipated_max_y_va,%.12f\n", max (yva2));
    fclose (fid);
    S1 = load (fullfile (simdir, "steady_state_results.mat"));
    p = S1.ss_params(:);
    fid = fopen (fullfile (outdir, "ss_params_ours.csv"), "w");
    fprintf (fid, "%.15g\n", p);
    fclose (fid);
    if (numel (args) >= 4)
      S0 = load (args{4});
      p0 = S0.ss_params(:);
      fid = fopen (fullfile (outdir, "ss_params_compare.txt"), "w");
      fprintf (fid, "name,value\nn,%d\nmax_rel_gap,%.6e\n", numel (p0), max (abs (p - p0) ./ abs (p0)));
      fclose (fid);
    endif
  endif
endfunction

function msg = run_script (script)
  ## runs the authors' script in this function's own workspace, so its clearvars touches nothing else
  msg = "";
  try
    run (script);
  catch err
    msg = err.message;
  end_try_catch
endfunction

driver ();
