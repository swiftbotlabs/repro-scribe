"""A plain Agent.run reply should be the model's text. Checks whether result.text starts with an agent label."""
import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from _offline import offline_model
from openminion import Agent

with offline_model() as model, Agent(instructions="Answer in one short sentence.", model=model) as agent:
    text = agent.run("Say hello.", timeout_seconds=60).text
print(f"result.text = {text!r}")
if text.split(":", 1)[0] in ("openminion", agent.agent_id or "openminion") and ":" in text[:40]:
    print("FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break")
    sys.exit(1)
print("ok: reply text is unlabelled")
