## Stand-in for MATLAB's optimoptions (Optimization Toolbox), written for this improvement.
## Returns Octave's optimset defaults for the named solver, with the name/value pairs given.
## MATLAB's Display value "none" becomes Octave's "off". Other MATLAB-only names are kept as
## fields; Octave's solvers ignore names they do not know.
function opts = optimoptions (solver, varargin)
  if (ischar (solver))
    opts = optimset (solver);
  else
    opts = optimset ();
  endif
  for k = 1:2:numel (varargin)
    name = varargin{k};
    val = varargin{k+1};
    if (strcmpi (name, "Display") && strcmpi (val, "none"))
      val = "off";
    endif
    opts.(name) = val;
  endfor
endfunction
