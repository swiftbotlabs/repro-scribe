"""Agent(output_type=Model): does the model get told the schema? Uses a field name that appears nowhere else."""
import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
from pydantic import BaseModel
from _offline import offline_model, sent_text
from openminion import Agent


class Answer(BaseModel):
    zebra_crossing_count: int


with offline_model() as model, Agent(instructions="Answer the question.", output_type=Answer, model=model) as agent:
    try:
        out = agent.run("How many zebra crossings are on a short street?", timeout_seconds=60).output
        print(f"output: {out!r}")
    except Exception as exc:  # the point is what was sent, not whether validation passed
        print(f"run raised {type(exc).__name__}: {str(exc)[:160]}")
if "zebra_crossing_count" not in sent_text():
    print("FAIL: no request to the model mentions the output_type field 'zebra_crossing_count', so the model is never told the schema")
    sys.exit(1)
print("ok: the schema reached the model")
