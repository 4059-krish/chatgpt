#!/bin/sh
set -eu
PROFILE="$HOME/.bash_profile"
if [ ! -f "$PROFILE" ]; then
  echo "No $PROFILE found."
  exit 0
fi
python3 - "$PROFILE" <<'PY'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
s = p.read_text()
marker = "# KYREINOS_AUTO_START"
if marker in s:
    before = s.split(marker, 1)[0].rstrip()
    p.write_text(before + "\n" if before else "")
    print("Removed KYREINOS auto-start block.")
else:
    print("No KYREINOS auto-start block found.")
PY
