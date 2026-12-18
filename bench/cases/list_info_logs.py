"""Plain `openminion tasks list` (no --verbose) on a fresh, documented setup: is the output just the task list?"""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
from _offline import configured_home, openminion

env = configured_home()
r = openminion("tasks", "list", env=env)
info = [l for l in r.stderr.splitlines() if " INFO " in l]
print(f"tasks list: exit {r.returncode}; stdout {len(r.stdout.splitlines())} lines; stderr {len(info)} INFO log lines")
for l in info[:2]:
    print("  " + l[:160])
for pid in filter(str.isdigit, os.listdir("/proc")):  # clean up anything it started
    try:
        if os.environ["OPENMINION_HOME"] in open(f"/proc/{pid}/cmdline", "rb").read().decode("utf-8", "replace"):
            os.kill(int(pid), 15)
    except OSError:
        pass
if info:
    print(f"FAIL: every plain `tasks list` prints {len(info)} INFO bootstrap log lines (tool registration) before the answer")
    sys.exit(1)
print("ok: no log noise")
