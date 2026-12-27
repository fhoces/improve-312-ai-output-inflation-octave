## Stand-in for MATLAB's contains, written for this improvement.
## tf = contains (str, pattern): true where str holds any of the patterns as a substring (case-sensitive).
function tf = contains (str, pattern)
  if (ischar (str))
    str = {str};
  endif
  if (ischar (pattern))
    pattern = {pattern};
  endif
  tf = false (size (str));
  for i = 1:numel (str)
    for j = 1:numel (pattern)
      if (! isempty (strfind (str{i}, pattern{j})))
        tf(i) = true;
        break;
      endif
    endfor
  endfor
endfunction
