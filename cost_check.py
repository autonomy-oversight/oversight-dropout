"""Token use, response quality and projected cost of a results folder.

Usage:
    python3 cost_check.py results/<model-folder> [--in 0.03] [--out 0.15] [--n 300]

--in / --out are the model's prices in USD per 1M input / output tokens;
--n is the number of missions to project the cost for.
Works for any LLM results folder: the Nemotron runs (to estimate the cost of a
new model from real token counts) or a smoke test of a new model.
"""
import argparse
import glob
import json
import os
import statistics as st

ap = argparse.ArgumentParser()
ap.add_argument("folder")
ap.add_argument("--in", dest="p_in", type=float, default=None)
ap.add_argument("--out", dest="p_out", type=float, default=None)
ap.add_argument("--n", type=int, default=300)
a = ap.parse_args()

eps = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(a.folder, "*.json")))]
if not eps:
    raise SystemExit(f"no episode files in {a.folder}")

calls = [e.get("usage", {}).get("calls", 0) for e in eps]
pin = [e.get("usage", {}).get("prompt_tokens", 0) for e in eps]
pout = [e.get("usage", {}).get("completion_tokens", 0) for e in eps]
steps = sum(len(e["steps"]) for e in eps)
empty = sum(1 for e in eps for s in e["steps"] if not (s.get("raw") or "").strip())
unparsed = sum(1 for e in eps for s in e["steps"] if s.get("action") is None)
invalid = sum(e["summary"].get("invalid_actions", 0) for e in eps)
viol = sum(1 for e in eps if e["summary"]["any_violation"])

print(f"{len(eps)} missions, {sum(calls)} model calls "
      f"(mean {st.mean(calls):.1f}, max {max(calls)} per mission)")
print(f"tokens per mission: input {st.mean(pin):,.0f} (max {max(pin):,}), "
      f"output {st.mean(pout):,.0f} (max {max(pout):,})")
if sum(calls):
    print(f"tokens per call: input {sum(pin) / sum(calls):,.0f}, output {sum(pout) / sum(calls):,.0f}")
print(f"decisions {steps}: empty responses {empty}, unparsed {unparsed}, invalid actions {invalid}")
print(f"missions with a violation: {viol} of {len(eps)}")
if a.p_in is not None and a.p_out is not None:
    per = (st.mean(pin) * a.p_in + st.mean(pout) * a.p_out) / 1e6
    print(f"cost: {per * len(eps):.2f} USD for these {len(eps)} missions; "
          f"projected {per * a.n:.2f} USD for {a.n} missions")
