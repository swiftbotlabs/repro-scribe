"""Run one openminion command on a fresh home set up the documented way (`setup --no-chat`, dummy key, no provider call).

  python bench/cases/on_setup.py mcp import --from missing.json
Exits with the command's own exit code and prints its output, so `reproduce` sees exactly what a user would."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from _offline import configured_home, openminion

env = configured_home()
r = openminion(*sys.argv[1:], env=env)
sys.stdout.write(r.stdout)
sys.stderr.write(r.stderr)
sys.exit(r.returncode)
