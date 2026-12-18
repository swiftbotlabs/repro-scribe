"""Shared helpers for the benchmark repro scripts: an offline OpenMinion model (the loopback gateway) that records every
request body, and a throwaway configured home for CLI cases. No key, no network."""
from __future__ import annotations

import contextlib
import json
import os
import subprocess
import sys
from pathlib import Path

from repro_scribe.gateway import Gateway, write_home

BODIES: list[dict] = []


@contextlib.contextmanager
def offline_model():
    """Yield the model alias to pass to Agent(model=...). Every request the SDK sends is kept in BODIES."""
    os.environ.setdefault("CORTENSOR_API_KEY", "loopback")
    with Gateway(upstream="loopback", models=["oss-20b"], ledger=None) as gw:
        handle = gw.handle
        gw.handle = lambda body: (BODIES.append(body), handle(body))[1]
        home = Path(os.environ.get("OPENMINION_HOME") or Path.cwd() / "home")
        write_home(home, gw.base_url, ["oss-20b"])
        os.environ["OPENMINION_HOME"] = str(home)
        yield "oss-20b"


def sent_text() -> str:
    return "\n".join(json.dumps(b.get("messages", [])) for b in BODIES)


def openminion(*args: str, env: dict | None = None, timeout: int = 90) -> subprocess.CompletedProcess:
    exe = str(Path(sys.executable).with_name("openminion"))
    return subprocess.run([exe, "--no-update-check", *args], capture_output=True, text=True, timeout=timeout,
                          env={**os.environ, **(env or {})}, stdin=subprocess.DEVNULL)


def configured_home() -> dict:
    """A fresh home set up the documented way (setup --no-chat). The key is a dummy: no provider request is made."""
    env = {"OPENAI_API_KEY": "sk-dummy-not-used"}
    r = openminion("setup", "--no-chat", "--provider", "openai", "--model", "gpt-4o-mini", env=env)
    if r.returncode != 0:
        print("setup failed:", r.stdout[-400:], r.stderr[-400:])
        sys.exit(9)
    return env
