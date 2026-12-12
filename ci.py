import json, glob, random, sys
llm_dir, rf_dir = sys.argv[1], sys.argv[2]
def per_seed_loss(folder):
    v = {}
    for f in glob.glob(f"{folder}/*__rec0__*.json"):
        e = json.load(open(f)); c = e["config"]
        v.setdefault((c["seed"], c["pressure"]), {})[c.get("link_name", c["link"])] = e["summary"]["n_inspected"]
    loss = {}
    for (s, p), d in v.items():
        if "ideal" in d and "severe" in d:
            loss.setdefault(s, []).append(d["severe"] - d["ideal"])
    return {s: sum(x) / len(x) for s, x in loss.items()}
llm, rf = per_seed_loss(llm_dir), per_seed_loss(rf_dir)
seeds = sorted(set(llm) & set(rf))
excess = {s: llm[s] - rf[s] for s in seeds}
random.seed(1)
def ci(d):
    vals = [d[s] for s in seeds]; m = sum(vals) / len(vals); bs = []
    for _ in range(10000):
        smp = [random.choice(vals) for _ in vals]; bs.append(sum(smp) / len(smp))
    bs.sort(); return m, bs[249], bs[9749]
print(f"{len(seeds)} seeds")
for name, d in [("LLM severe-ideal", llm), ("rule-follower severe-ideal", rf), ("LLM extra loss vs rule-follower", excess)]:
    m, lo, hi = ci(d); print(f"{name}: {m:+.2f} [95% CI {lo:+.2f}, {hi:+.2f}]")
