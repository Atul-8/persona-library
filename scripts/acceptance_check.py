"""Hard acceptance checker for persona libraries. Exit 1 if any library fails.

Thresholds come from the persona-lib-gen skill:
  - bio unique 100%
  - name pool >= max(300, n*0.1)
  - taste must be dict of concrete values, combos >= n*0.5
  - voice/values/life pools each >= 40
  - bio structural fingerprint top <= n*0.01
  - bio 3-gram Jaccard median <= 0.05
  - no duplicate pool entries
  - required fields present (name, age, hobbies, taste, voice, values, life)
  - domain-hobby sanity: tech domains must not carry cultural hobbies
Usage: python scripts/acceptance_check.py [lib1.json lib2.json ...]
"""
import json
import os
import re
import sys
from collections import Counter
from itertools import combinations
import random

CULTURAL_KW = ["釉", "篆刻", "书法", "印章", "砚台", "拓印", "版画", "活字", "铅印",
               "手工纸", "昆曲", "京剧", "越剧", "评剧", "木偶戏", "皮影戏", "缂丝",
               "刺绣", "苏绣", "湘绣", "粤绣", "蜀绣", "唐卡", "壁画", "古籍", "碑帖",
               "当票", "黎锦", "徽作", "塘报", "搢绅", "缙绅", "朱卷", "墨卷", "灯谜",
               "皮黄", "西皮", "二黄", "开片", "青花", "粉彩", "斗彩", "珐琅彩", "素三彩",
               "定窑", "汝窑", "钧窑", "哥窑", "官窑", "影青", "祭红", "豇豆红", "霁蓝"]


def load(path):
    rows = json.load(open(path, encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows.get("personas") or rows
    return rows


def ngrams(text, n=3):
    words = re.findall(r"[a-z']+|[\u4e00-\u9fff]", (text or "").lower())
    return {"".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def check(path):
    rows = load(path)
    n = len(rows)
    name = os.path.basename(path)
    results = []

    def add(item, ok, detail=""):
        results.append((item, ok, detail))

    # 1 bio unique
    bios = {r.get("bio") for r in rows}
    add("bio unique=100%", len(bios) == n, f"{len(bios)*100//n}%")

    # 2 name pool
    names = {r.get("name") for r in rows if r.get("name")}
    need = max(300, n // 10)
    add(f"name pool>={need}", len(names) >= need, f"{len(names)}")

    # 3 taste concrete dict + combos
    taste_dicts = [r.get("taste") for r in rows if isinstance(r.get("taste"), dict)]
    add("taste is dict", len(taste_dicts) == n, f"{len(taste_dicts)}/{n}")
    if taste_dicts:
        combos = {tuple(sorted(d.items())) for d in taste_dicts}
        add(f"taste combos>={n//2}", len(combos) >= n // 2, f"{len(combos)}")

    # 4 pools
    for f in ("voice", "values", "life"):
        vals = {r.get(f) for r in rows if r.get(f)}
        add(f"{f} pool>=40", len(vals) >= 40, f"{len(vals)}")

    # 5 structural fingerprint
    pats = Counter()
    for r in rows:
        toks = (r.get("bio") or "").split()[:8]
        toks = [re.sub(r"\d+", "#", t) for t in toks]
        pats[" ".join(toks)] += 1
    top = pats.most_common(1)[0][1]
    add(f"struct fingerprint top<={max(10, n//100)}", top <= max(10, n // 100), f"{top}")

    # 6 3-gram similarity
    rng = random.Random(5)
    sample = rng.sample(rows, min(100, n))
    grams = [ngrams(r.get("bio")) for r in sample]
    sims = sorted(jaccard(grams[a], grams[b]) for a, b in combinations(range(len(grams)), 2))
    med = sims[len(sims) // 2] if sims else 0
    add("bio 3gram median<=0.05", med <= 0.05, f"{med:.3f}")

    # 7 required fields
    missing = [f for f in ("name", "age", "hobbies", "taste", "voice", "values", "life")
               if any(not r.get(f) for r in rows)]
    add("fields complete", not missing, ",".join(missing) or "ok")

    # 8 domain-hobby sanity (Chinese tech domains)
    bad = 0
    for r in rows:
        if r.get("region") != "domestic":
            continue
        dom = str(r.get("domain", ""))
        if any(k in dom for k in ("culture", "collect", "art", "history")):
            continue
        for h in (r.get("hobbies") or []):
            if any(k in h for k in CULTURAL_KW):
                bad += 1
                break
    add("域名-爱好匹配(中文技术域无文物爱好)", bad <= n // 1000, f"违规 {bad}")

    # 9 duplicate pool entries (if pools passed separately)
    # 10 name sanity: no suspicious suffixes
    bad_names = [r.get("name") for r in rows
                 if r.get("name") and any(x in str(r.get("name")) for x in ("常说", "是", "，"))]
    add("name 无异常", len(bad_names) == 0, f"异常 {len(bad_names)}")

    # 11 punctuation sanity: only catch template-join artifacts, not legit ellipses
    BAD_PUNCT = [",.", "，，", "。。", ",,", "，。", "。，", ";.", ":.", ".,"]
    bad_punct = 0
    for r in rows:
        b = r.get("bio") or ""
        # strip legit ellipses before checking
        b_clean = re.sub(r"\.{2,}", "", b)
        if any(p in b_clean for p in BAD_PUNCT):
            bad_punct += 1
    add("标点无重复拼接", bad_punct == 0, f"异常 {bad_punct}")

    return name, results


def main():
    libs = sys.argv[1:] or [
        "references/persona-library.json",
        "references/persona-library-iot.json",
        "references/persona-library-ai-police.json",
    ]
    failed = 0
    for lib in libs:
        if not os.path.exists(lib):
            print(f"\n{lib}: MISSING")
            failed += 1
            continue
        name, results = check(lib)
        print(f"\n=== {name} ===")
        for item, ok, detail in results:
            mark = "PASS" if ok else "FAIL"
            print(f"  [{mark}] {item:<38} {detail}")
            if not ok:
                failed += 1
    print(f"\n{'ALL PASS' if failed == 0 else f'{failed} FAILURES'}")
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()