"""Recompute the judge scores in scores.csv from the per-row platform predictions.

  python score_predictions.py            -> mean llm-as-a-judge (and tool_call_equivalence) per file in predictions/
Each line of a predictions file is one scored assistant turn (230 turns for the 182 test rows), with the
platform judge's 0/1 verdict under "llm-as-a-judge". The base-model scores (0.383, 0.270) come from the
platform's training reports (slm metrics), which publish no per-row file.
"""
import json
from pathlib import Path

for f in sorted((Path(__file__).parent / "predictions").glob("*.jsonl")):
    rows = [json.loads(l) for l in open(f)]
    mean = lambda k: sum(r.get(k) or 0 for r in rows) / len(rows)
    print(f"{f.stem:45s} turns {len(rows)}  llm-as-a-judge {mean('llm-as-a-judge'):.3f}  tool_call_equivalence {mean('tool_call_equivalence'):.3f}")
