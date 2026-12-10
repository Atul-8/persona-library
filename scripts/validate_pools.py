"""Validate both diversity pool JSON files."""
import json

for f in ("references/diversity-pools.json", "references/diversity-pools-cn.json"):
    try:
        d = json.load(open(f, encoding="utf-8"))
        print(f, "OK")
        for k, v in d.items():
            if k.startswith("_"):
                continue
            if isinstance(v, list):
                print("  ", k, len(v))
            elif isinstance(v, dict):
                print("  ", k, {kk: len(vv) for kk, vv in v.items()})
    except Exception as e:
        print(f, "FAIL", e)