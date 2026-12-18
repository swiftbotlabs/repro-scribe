"""A read-only `openminion status tools` should not leave a background process running after it exits."""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(__file__))
from _offline import configured_home, openminion

env = configured_home()
home = os.environ["OPENMINION_HOME"]
r = openminion("status", "tools", env=env)
print(f"status tools: exit {r.returncode}; {r.stdout.strip().splitlines()[0] if r.stdout.strip() else '(no stdout)'}")
time.sleep(2)
left = []
for pid in filter(str.isdigit, os.listdir("/proc")):
    try:
        cmd = open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode()
    except OSError:
        continue
    if home in cmd and int(pid) != os.getpid():
        left.append((int(pid), cmd[:160]))
for pid, cmd in left:
    print(f"still running after the command exited: pid {pid}: {cmd}")
    os.kill(pid, 15)
if left:
    print(f"FAIL: a read-only status command started {len(left)} background process(es) (an OpenMinion daemon) that outlive it")
    sys.exit(1)
print("ok: nothing left running")
