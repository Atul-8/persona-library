"""Append extra entries to the diversity pools (dedupe on write)."""
import json

EN_NEW = {
    "voice": [
        "writes in present tense even for past events", "uses 'basically' as filler",
        "starts sentences with 'so'", "uses 'honestly' to open opinions",
        "writes in short bursts separated by dashes", "uses ALL CAPS for emphasis, sparingly",
        "never capitalizes 'i'", "writes in a chatty newsletter voice",
        "uses 'y'all' regardless of origin", "writes like a lab notebook",
        "writes like a changelog", "writes like a support ticket",
        "uses numbered steps for everything", "writes in second person",
        "addresses the reader directly as 'you'", "uses the rhetorical 'we'",
        "avoids pronouns entirely", "uses 'one' as a pronoun",
        "writes in sentence fragments only", "uses colon-led lists mid-paragraph",
        "writes in a deadpan monotone", "uses understatement for everything",
        "writes with heavy self-deprecation", "uses 'tbh' as punctuation",
        "writes in a rushed, breathless style", "uses 'anyway' to change topic",
        "writes in a formal register then drops slang suddenly", "uses emoji as section headers",
        "writes in a terse telegraphic style", "uses 'long story short' constantly",
    ],
    "values": [
        "prefers boring technology", "wants fewer, better tools", "believes in buying local",
        "thinks second-hand is underrated", "values quiet over features",
        "wants products to be serviceable", "believes in writing it down",
        "thinks standards exist for a reason", "distrusts anything with an app",
        "prefers wired connections", "believes in physical backups",
        "thinks subscriptions are a trap", "values longevity over novelty",
        "believes in learning by breaking things", "thinks most features are bloat",
        "prefers one good knife to ten gadgets", "believes in fixing over replacing",
        "thinks small is beautiful", "values focus over multitasking", "believes in showing your work",
    ],
    "life": [
        "works from home and hates it", "has a standing desk and ignores it",
        "keeps tools in the trunk of the car", "lost the workshop to a home office",
        "shares a studio with a ceramics collective", "lives above a shop",
        "commutes by bicycle in all weather", "has a shed with a padlock and a space heater",
        "keeps a spare bench at a friend's place", "moved to a farm and commutes weekly",
        "works nights and sleeps at noon", "has three unfinished projects on the kitchen table",
        "keeps everything in a single toolbox", "has a partner who also builds things",
        "has a kid who steals the multimeter", "rents a garage from a neighbor",
        "works from a converted balcony", "keeps the soldering iron in the kitchen",
        "lives in a shared house with a workshop", "has a basement full of parts",
    ],
}

CN_NEW = {
    "voice": [
        "说话爱带脏字但不骂人", "爱用「说白了」", "爱用「其实」开头", "爱用「有一说一」",
        "爱用「讲真」", "爱用「懂的都懂」", "爱用「笑死」", "爱用「离谱」", "爱用「绝了」",
        "爱用「牛」", "爱用「强」", "爱用「菜」", "爱用「佛系」", "爱用「躺平」",
        "爱用「内卷」", "爱用「格局」", "爱用「闭环」", "爱用「赋能」（反讽）",
        "爱用「抓手」（反讽）", "爱用「打法」（反讽）",
    ],
    "values": [
        "能用国产就用国产", "能用进口就用进口", "便宜没好货", "一分钱一分货",
        "开源就是正义", "闭源也能接受", "稳定压倒一切", "折腾才是乐趣", "够用就好",
        "要买就买最好", "先解决有没有", "再解决好不好的", "信数据不信感觉",
        "信经验不信数据", "信自己不信专家",
    ],
    "life": [
        "住在城中村", "住在老小区", "租的房子", "刚买的二手房", "和父母住",
        "一个人住", "和对象住", "养了只猫", "养了只狗", "每天挤地铁",
        "开车通勤", "骑电动车", "在家办公", "在工厂上班", "自己开公司",
    ],
}


def merge(path, extra):
    d = json.load(open(path, encoding="utf-8"))
    for k, items in extra.items():
        cur = d.get(k, [])
        seen = set(cur)
        added = 0
        for it in items:
            if it not in seen:
                cur.append(it)
                seen.add(it)
                added += 1
        d[k] = cur
        print(f"{path} {k}: +{added} -> {len(cur)}")
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# also dedupe hobbies/taste in place
def dedupe(path):
    d = json.load(open(path, encoding="utf-8"))
    for k, v in list(d.items()):
        if k.startswith("_"):
            continue
        if isinstance(v, list):
            seen, out = set(), []
            for x in v:
                if x not in seen:
                    seen.add(x)
                    out.append(x)
            if len(out) != len(v):
                print(f"{path} {k}: dedupe {len(v)} -> {len(out)}")
            d[k] = out
        elif isinstance(v, dict):
            for kk, vv in v.items():
                if isinstance(vv, list):
                    seen, out = set(), []
                    for x in vv:
                        if x not in seen:
                            seen.add(x)
                            out.append(x)
                    if len(out) != len(vv):
                        print(f"{path} {k}.{kk}: dedupe {len(vv)} -> {len(out)}")
                    d[k][kk] = out
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    merge("references/diversity-pools.json", EN_NEW)
    merge("references/diversity-pools-cn.json", CN_NEW)
    dedupe("references/diversity-pools.json")
    dedupe("references/diversity-pools-cn.json")
    print("done")