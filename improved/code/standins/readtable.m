## Stand-in for MATLAB's readtable, written for this improvement, for a CSV file with one
## header row and numeric columns only. Returns a struct with one field per header name.
function t = readtable (file)
  fid = fopen (file, "r");
  if (fid < 0)
    error ("readtable stand-in: cannot open %s", file);
  endif
  header = fgetl (fid);
  fclose (fid);
  names = strtrim (strsplit (header, ","));
  data = dlmread (file, ",", 1, 0);
  if (columns (data) != numel (names))
    error ("readtable stand-in: %d names, %d columns in %s", numel (names), columns (data), file);
  endif
  t = struct ();
  for k = 1:numel (names)
    t.(names{k}) = data(:, k);
  endfor
endfunction
