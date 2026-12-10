"""Inventory every persona library: count, diversity metrics, completeness."""
import json
import os
from collections import Counter

LIBS = [
    ("references/persona-library.json", "主库"),
    ("references/persona-library-foreign.json", "主库-国外"),
    ("references/persona-library-domestic.json", "主库-国内"),
    ("references/persona-library-iot.json", "IoT/智能家居"),
    ("references/persona-library-ai-police.json", "AI 警察"),
    ("references/persona-library-ai-hater.json", "AI 厌恶(旧)"),
    ("references/persona-library-ai-hater.v1.json", "AI 厌恶(备份)"),
    ("references/persona-library.v1.json", "主库(备份v1)"),
]


def metrics(path):
    rows = json.load(open(path, encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows["personas"]
    n = len(rows)
    out = {"n": n}
    for f in ("personality", "voice", "hobbies", "taste", "values", "life",
              "hot_take", "check_criteria", "attack_style"):
        vals = [r.get(f) for r in rows if r.get(f)]
        if not vals:
            out[f] = "—"
            continue
        if isinstance(vals[0], list):
            out[f] = f"{len({tuple(v) for v in vals})} 组合"
        else:
            out[f] = len({str(v) for v in vals})
    out["bio_unique"] = f"{len({r.get('bio') for r in rows}) * 100 // n}%"
    out["regions"] = dict(Counter(r.get("region") for r in rows))
    return out


def main():
    print(f"{'库':<16} {'人数':>6} {'性格':>5} {'语言':>5} {'爱好':>6} {'品味':>4} {'观点':>5} {'检查项':>6} {'bio唯一':>7}")
    print("-" * 78)
    for path, label in LIBS:
        if not os.path.exists(path):
            print(f"{label:<16} MISSING")
            continue
        m = metrics(path)
        print(f"{label:<16} {m['n']:>6} {str(m['personality']):>5} {str(m['voice']):>5} "
              f"{str(m['hobbies']):>6} {str(m['taste']):>4} {str(m['hot_take']):>5} "
              f"{str(m['check_criteria']):>6} {m['bio_unique']:>7}")
        if m.get("regions") and len(m["regions"]) > 1:
            print(f"{'':<16} regions: {m['regions']}")
        if m.get("attack_style") not in ("—", None):
            print(f"{'':<16} attack_style kinds: {m['attack_style']}")


if __name__ == "__main__":
    main()