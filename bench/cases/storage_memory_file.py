"""`openminion storage verify` (no --sqlite) should check the home's databases, not create a file named ':memory:' in the cwd."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from _offline import configured_home, openminion

env = configured_home()
r = openminion("storage", "verify", env=env)
print(r.stdout.strip()[-400:])
made = [f for f in os.listdir(".") if f == ":memory:"]
if made:
    print(f"FAIL: storage verify reported pass but checked a new file named ':memory:' in {os.getcwd()} instead of the home's databases")
    sys.exit(1)
print("ok: no ':memory:' file")
