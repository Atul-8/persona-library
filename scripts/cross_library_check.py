"""Cross-library twin check: find people sharing both hobbies and taste across libs."""
import json
import sys


def load(path):
    rows = json.load(open(path, encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows.get("personas") or rows
    return rows


def key(p):
    t = p.get("taste") or {}
    if not isinstance(t, dict):
        t = {}
    return (tuple(sorted(p.get("hobbies") or [])), tuple(sorted(t.items())))


def main():
    libs = sys.argv[1:] or [
        "references/persona-library.json",
        "references/persona-library-iot.json",
        "references/persona-library-ai-police.json",
    ]
    data = {p: load(p) for p in libs}
    keys = {p: {} for p in libs}
    for p in libs:
        for r in data[p]:
            keys[p].setdefault(key(r), []).append(r)

    total_bad = 0
    for i in range(len(libs)):
        for j in range(i + 1, len(libs)):
            a, b = libs[i], libs[j]
            overlap = set(keys[a]) & set(keys[b])
            cnt = sum(len(keys[b][k]) for k in overlap)
            total_bad += cnt
            pct = cnt * 100 // max(len(data[b]), 1)
            print(f"{a.split('/')[-1]} x {b.split('/')[-1]}: "
                  f"{len(overlap)} shared keys, {cnt} twin people ({pct}% of second lib)")
            for k in list(overlap)[:3]:
                x, y = keys[a][k][0], keys[b][k][0]
                print(f"    {x['id']} ({x.get('name')}) <-> {y['id']} ({y.get('name')})")
    print(f"\nTOTAL twins: {total_bad}")
    sys.exit(0 if total_bad == 0 else 1)


if __name__ == "__main__":
    main()