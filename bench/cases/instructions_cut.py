"""How much of Agent(instructions=...) reaches the model? 40 numbered rules (~2,000 chars); look for each in the requests sent."""
import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from _offline import offline_model, sent_text
from openminion import Agent

rules = " ".join(f"Rule {i:02d}: always end your answer with the word MARK{i:02d}." for i in range(1, 41))
with offline_model() as model, Agent(instructions=rules, model=model) as agent:
    agent.run("Say hello.", timeout_seconds=60)
body = sent_text()
last = max((i for i in range(1, 41) if f"MARK{i:02d}" in body), default=0)
print(f"instructions: {len(rules)} chars, 40 rules; last rule present in any model request: {last}")
if last < 40:
    print(f"FAIL: rules {last + 1}-40 never reached the model and the caller got no warning")
    sys.exit(1)
print("ok: all 40 rules reached the model")
