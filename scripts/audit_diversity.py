"""Audit persona library diversity: per-field unique counts and bio template similarity."""
import json
import re
import sys
from collections import Counter


def audit(path, label):
    rows = json.load(open(path, encoding="utf-8"))
    print(f"\n=== {label} ({len(rows)} people) ===")

    def uniq(field):
        vals = [r.get(field) for r in rows if r.get(field)]
        if not vals:
            return
        c = Counter(vals)
        print(f"  {field:<18} unique={len(c):>4}  top3={c.most_common(3)}")

    for f in ("personality", "hot_take", "role", "culture", "content_habit",
              "education", "spending", "ai_attitude", "attack_style"):
        uniq(f)

    # bio template: first 6 tokens pattern
    pats = Counter()
    for r in rows:
        bio = r.get("bio", "")
        # normalize numbers and names
        key = re.sub(r"\d+", "#", bio[:90])
        key = re.sub(r"^[A-Z][a-z]+ is", "<NAME> is", key)
        pats[key[:70]] += 1
    print(f"  bio 前70字符模板: unique={len(pats)}  top3={[(k[:45], v) for k, v in pats.most_common(3)]}")


if __name__ == "__main__":
    audit("references/persona-library-ai-hater.json", "AI haters")
    audit("references/persona-library-iot.json", "IoT")
    audit("references/persona-library.json", "main 20000 (reference)")