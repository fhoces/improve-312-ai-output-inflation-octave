## Driver for check B of study 312 (our own code; it calls the authors' unchanged model files).
## The authors' 1.5 percent a year scenario, unanticipated: the TFP path of their main run scaled
## by 1.5/0.5 around its start, as their robustness script does for its scenario 4; then, each
## quarter, agents expect no further change (the paper's unanticipated case, its equation 12).
## Usage: octave-cli driver_b.m <working DSGE_Model folder> <out folder> [factor] [file prefix]
## factor 3 (default) gives 1.5 percent a year; factor 0 gives no AI shock (test T1, GDP must stay at 0).
1;
function driver_b ()
  args = argv ();
  workdir = args{1}; outdir = args{2};
  factor = 3; prefix = "large";
  if (numel (args) >= 3) factor = str2double (args{3}); endif
  if (numel (args) >= 4) prefix = args{4}; endif
  here = fileparts (mfilename ("fullpath"));
  addpath (fullfile (here, "standins"));
  [gdp, lr] = run_b (workdir, factor);
  q = (1:numel (gdp))';
  fid = fopen (fullfile (outdir, [prefix "_unanticipated.csv"]), "w");
  fprintf (fid, "quarter,gdp_pct\n");
  fprintf (fid, "%d,%.10f\n", [q, 100 * (gdp(:) - 1)]');
  fclose (fid);
  fid = fopen (fullfile (outdir, [prefix "_scalars.csv"]), "w");
  fprintf (fid, "name,value\nlong_run_gdp_pct,%.12f\n", lr);
  fclose (fid);
endfunction

function [gdp, lr] = run_b (workdir, factor)
  cd (fullfile (workdir, "Simulation"));
  run (fullfile (workdir, "setpath.m"));
  US_model_spec;
  US_model_setup;
  trnlength = 40; horizon = 200;
  ss_init = ss;
  SET.param.rho_a_ = 0 * SET.param.rho_a_;
  US_AI_TFP_scaling;
  tfpmat = (tfpmat - tfpmat(:,1)) * factor + tfpmat(:,1);
  Qt = zeros (n_bp, n_bp, trnlength);
  Qt(:,:,1) = Q;
  for t = trnlength:-1:2
    t0 = time ();
    SET.param.a_ss_ = tfpmat(:,t);
    p = calc_ss (SET);
    s = update_steady_state (SET, p);
    SET.ss = s;
    if (t == trnlength)
      lr = 100 * (s.y_va / ss_init.y_va - 1);
    endif
    m = mats_file (SET);
    Qt(:,:,t) = m.Q;
    printf ("B step %d done in %.0f s\n", t, time () - t0); fflush (stdout);
  endfor
  y = zeros (n_bp, horizon);
  y0 = y_ss;
  for t = 1:horizon
    y0 = Qt(:,:,min (t, trnlength)) * y0;
    y(:,t) = y0;
  endfor
  out = constant_price_quantities (y, SET, y_ss);
  gdp = out.gdp;
endfunction

driver_b ();
