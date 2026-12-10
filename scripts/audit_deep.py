"""Deep audit: repetition rates, bio structural similarity, missing dimensions."""
import json
import re
from collections import Counter
from itertools import combinations


def load(path):
    rows = json.load(open(path, encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows["personas"]
    return rows


def rep_rate(rows, field):
    vals = [str(r.get(field)) for r in rows if r.get(field)]
    if not vals:
        return None
    c = Counter(vals)
    return len(c), len(vals) / len(c)


def bio_ngrams(bio, n=3):
    words = re.findall(r"[a-z']+", bio.lower())
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def audit(path, label):
    rows = load(path)
    n = len(rows)
    print(f"\n{'='*76}\n{label}  ({n} people)\n{'='*76}")

    print("\n-- 重复度：池子大小 vs 平均每值人数 --")
    for f in ("personality", "voice", "values", "life", "hot_take", "role",
              "education", "spending", "engagement", "content_habit"):
        r = rep_rate(rows, f)
        if r is None:
            continue
        uniq, avg = r
        flag = " <-- 重复偏高" if avg > 50 else ""
        print(f"  {f:<14} unique={uniq:>4}  avg/值={avg:>6.1f}{flag}")

    # taste 组合重复
    taste_combos = Counter()
    for r in rows:
        t = r.get("taste")
        if isinstance(t, list):
            taste_combos[tuple(sorted(t))] += 1
    if taste_combos:
        print(f"  {'taste 组合':<14} unique={len(taste_combos):>4}  "
              f"avg/值={n/len(taste_combos):>6.1f}")

    # bio 结构指纹：句式序列（人名/数字归一化后，取前 8 个 token 的 pattern）
    print("\n-- bio 结构指纹（前 8 词模式，top 10）--")
    pats = Counter()
    for r in rows:
        bio = r.get("bio", "")
        toks = bio.split()[:8]
        toks = [re.sub(r'\d+', '#', t) for t in toks]
        toks = [re.sub(r'^[A-Z][a-z]+$', '<NAME>', t) for t in toks]
        pats[" ".join(toks)] += 1
    for p, c in pats.most_common(10):
        print(f"  {c:>6}  {p[:64]}")

    # bio 长度分布（中文按字符，英文按词）
    def bio_len(b):
        s = b or ""
        return len(s) if re.search(r"[\u4e00-\u9fff]", s) else len(s.split())
    lens = sorted(bio_len(r.get("bio", "")) for r in rows)
    print(f"\n-- bio 长度（中文按字符/英文按词）: min={lens[0]} p25={lens[len(lens)//4]} "
          f"median={lens[len(lens)//2]} p75={lens[len(lens)*3//4]} max={lens[-1]}")

    # 3-gram 相似度抽样（100 对随机）
    import random
    rng = random.Random(3)
    sample = rng.sample(rows, min(120, n))
    grams = [bio_ngrams(r.get("bio", "")) for r in sample]
    sims = []
    for a, b in combinations(range(len(grams)), 2):
        sims.append(jaccard(grams[a], grams[b]))
    sims.sort()
    print(f"-- bio 两两 3-gram Jaccard: median={sims[len(sims)//2]:.3f} "
          f"p90={sims[int(len(sims)*0.9)]:.3f} max={sims[-1]:.3f}")

    # 缺失维度
    print("\n-- 字段完整性 --")
    present = {k for r in rows for k in r}
    for f in ("name", "age", "hobbies", "taste", "voice", "values", "life",
              "check_criteria", "verdict_style", "grammar_stance"):
        print(f"  {f:<16} {'✓' if f in present else '✗ 缺失'}")


if __name__ == "__main__":
    audit("references/persona-library.json", "主库 20000")
    audit("references/persona-library-iot.json", "IoT 6000")
    audit("references/persona-library-ai-police.json", "AI 警察 6000")