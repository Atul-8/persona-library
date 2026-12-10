"""Upgrade persona libraries: keep domain/ecosystem/platform distribution,
replace the narrow dimensions (personality/hobbies/taste/voice/values/life/bio)
with wide-pool samples.

Usage:
  python scripts/upgrade_library.py <lib.json> --pools <pools.json> --out <out.json> [--region foreign|domestic]
"""
import argparse
import json
import os
import random
import re

TASTE_KEYS = ["music", "film", "books", "design", "food"]

HOT_TAKE_EN = [
    "most benchmarks measure the wrong thing",
    "cheap hardware is underrated",
    "the datasheet is the only honest document",
    "good documentation beats clever code",
    "most 'solutions' are someone else's workaround",
    "the best tool is the one you've used for years",
    "half the specs on the box are fiction",
    "if it needs a cloud account, it's not yours",
    "reliability is a feature nobody markets",
    "the hard part is always power, heat, or timing",
    "you learn more from one failed build than ten tutorials",
    "nobody reads the errata until it bites",
    "a 5-dollar fix beats a 500-dollar replacement",
    "the community docs are better than the official ones",
    "everything works until you add the second device",
    "the first 80% is easy, the last 20% is the job",
    "measure twice, flash once",
    "if you can't explain it, you don't understand it yet",
    "most bugs are power or ground",
    "the firmware you ship is the one you can debug",
]
HOT_TAKE_CN = [
    "便宜的东西往往够用",
    "大部分参数是写给采购看的",
    "手册才是唯一诚实的文档",
    "文档写得好比代码写得巧重要",
    "很多所谓方案就是别人的绕路",
    "用熟了的老工具最好用",
    "标称值一半是虚的",
    "要联网账户的东西都不是你的",
    "稳定性没人营销但最值钱",
    "难点永远是电源、散热、时序",
    "一次失败比十篇教程有用",
    "没人看勘误表，直到被咬一口",
    "五块钱的修法胜过五百块的换新",
    "社区文档比官方文档靠谱",
    "一个器件好使，两个就开始玄学",
    "前八成容易，后两成才是活",
    "量两遍再焊",
    "讲不清楚就是没搞懂",
    "大多数 bug 是电源或地",
    "能调试的固件才是能发的固件",
]

SETUP_EN = [
    "a bench built around {eco}",
    "a {eco} setup that mostly works",
    "three {eco} boards in various states of assembly",
    "a {eco} pile they keep meaning to organize",
    "a dedicated {eco} corner of the flat",
]
SETUP_CN = [
    "一个以 {eco} 为核心的工作台",
    "一套勉强能跑的 {eco} 方案",
    "三块 {eco} 的板子，状态各不相同",
    "一堆 {eco} 的东西，一直想整理",
    "家里专门腾出的一角，全是 {eco}",
]

VOICE_CAP_EN = {
    "writes in lowercase with almost no punctuation": "types in lowercase, punctuation optional",
    "uses semicolons like a maniac": "uses semicolons like they're going out of style",
    "asks rhetorical questions in every reply": "answers questions with more questions",
    "starts every reply with 'actually'": "starts most replies with 'actually'",
    "types long paragraphs with no breaks": "writes walls of text with no paragraph breaks",
    "uses emoji ironically": "uses emoji only ironically",
    "never uses emoji": "never uses emoji",
    "writes in bullet points even in chat": "writes in bullet points even in chat",
    "quotes the spec section by number": "quotes the spec section by number",
    "answers with a single link": "answers with a single link",
    "answers with a single word": "answers with one word",
    "opens with 'not sure why everyone...'": "opens with 'not sure why everyone…'",
    "uses 'imo' and 'tbh' constantly": "sprinkles 'imo' and 'tbh' everywhere",
    "writes in all lowercase but perfect grammar": "types in lowercase with perfect grammar",
    "uses ellipses... a lot...": "uses ellipses... a lot...",
    "capitalizes Every Important Word": "Capitalizes Every Important Word",
    "writes like a telegram, short and clipped": "writes like a telegram, clipped and short",
    "swears casually, never aggressively": "swears casually but never meanly",
    "polite to a fault, then devastating": "polite until the last sentence, which is devastating",
    "uses analogies from their day job": "explains everything through work analogies",
    "writes in British English, spells things oddly": "spells things Britishly",
    "writes in American English, mocks British spelling": "mocks British spelling",
    "uses 'kindly' sarcastically": "uses 'kindly' with heavy sarcasm",
    "ends most sentences with a question": "ends most sentences with a question",
    "tells stories in the present tense": "tells stories in present tense",
    "writes in third person about themselves": "refers to themselves in third person",
    "uses a lot of parentheticals (like this)": "loves parentheticals (like this)",
    "uses footnotes in forum posts": "footnotes forum posts",
    "writes long, then edits to half": "writes long, then posts half",
    "leaves typos on purpose to seem human": "leaves the odd typo on purpose",
}
VOICE_CAP_CN = {
    "全是短句，一句一行": "说话一句一行",
    "爱用省略号……": "爱用省略号……",
    "爱用感叹号！": "爱用感叹号！",
    "爱用波浪号~": "爱用波浪号~",
    "爱用括号补充（像这样）": "爱用括号补充（像这样）",
    "爱用网络梗": "三句话一个网络梗",
    "爱用古语": "爱用古语",
    "爱用成语": "爱用成语",
    "爱用比喻": "爱打比方",
    "爱用反问": "爱用反问",
    "爱先结论后解释": "先给结论再解释",
    "爱先铺垫后结论": "先铺垫很久才给结论",
    "爱列一二三": "爱列一二三",
    "爱发长段落": "爱发大段文字",
    "爱发一句话": "常常只发一句",
    "爱用 emoji": "爱用 emoji",
    "从不用 emoji": "从不用 emoji",
    "爱用颜文字": "爱用颜文字",
    "爱用表情包": "爱发表情包",
    "爱引用他人": "爱引用别人的话",
    "爱引用数据": "爱引用数据",
    "爱自嘲": "爱自嘲",
    "爱怼人": "爱怼人",
    "爱阴阳怪气": "爱阴阳怪气",
    "爱讲道理": "爱讲道理",
    "爱讲故事": "爱讲故事",
    "爱讲段子": "爱讲段子",
    "爱用方言词": "爱夹方言词",
    "爱夹杂英文": "爱夹英文",
    "爱用书面语": "爱用书面语",
    "爱用口语": "全是口语",
    "爱用专业术语": "爱用专业术语",
    "爱用大白话": "全是大白话",
    "爱用缩写": "爱用缩写",
    "爱用拼音": "爱用拼音",
    "爱用火星文": "爱用火星文",
    "只回一个字": "常常只回一个字",
    "只发链接": "常常只发链接",
    "只发表情": "常常只发表情",
    "从不回复": "很少回复",
}


def load_pools(path):
    return json.load(open(path, encoding="utf-8"))


def pick(rng, pool):
    return pool[rng.randrange(len(pool))]


def sample(rng, pool, k):
    k = min(k, len(pool))
    return rng.sample(pool, k)


def cap(s):
    return s[:1].upper() + s[1:] if s else s


def build_bio_en(rng, p, pools):
    name = p.get("name") or ""
    if not name:
        # derive a name from the existing bio
        m = re.match(r"([A-Z][a-z]+(?: [A-Z][a-z]+)?) is a", p.get("bio", ""))
        name = m.group(1) if m else "They"
    age = rng.randint(24, 58)
    role = p.get("role", "maker")
    city = p.get("culture", "somewhere")
    edu = p.get("education", "self-taught")
    tenure = p.get("tenure", "around a while")
    eco = p.get("ecosystem", "some hardware")
    focus = p.get("focus", "a stubborn bug")
    ai = p.get("ai_attitude", "pragmatic")
    voice = pick(rng, pools["voice"])
    vcap = VOICE_CAP_EN.get(voice, voice)
    hobby_set = sample(rng, pools["hobbies"], rng.randint(2, 4))
    taste_cats = sample(rng, TASTE_KEYS, rng.randint(2, 3))
    taste = "; ".join(f"{c}: {pick(rng, pools['taste'][c])}" for c in taste_cats)
    setup = pick(rng, SETUP_EN).format(eco=eco)
    life = pick(rng, pools["life"])
    values = pick(rng, pools["values"])
    hot = pick(rng, HOT_TAKE_EN)

    template = rng.randrange(6)
    if template == 0:
        bio = (f"{name} is a {age}-year-old {role} in {city}, {edu} and {tenure}. "
               f"{cap(vcap)}. Runs {setup}. Hobbies: {', '.join(hobby_set)}. "
               f"Taste: {taste}. Current pain: {focus}. Life: {life}. Hot take: \"{hot}\".")
    elif template == 1:
        bio = (f"{name}, {age}, {role} in {city}. {cap(vcap)}. {cap(values)}. "
               f"Their bench has {setup}. Off-hours: {', '.join(hobby_set)}. "
               f"Currently stuck on {focus}. Life: {life}. Hot take: \"{hot}\".")
    elif template == 2:
        bio = (f"Meet {name} — {age}, {role}, {city}. {cap(vcap)} They keep {setup} running. "
               f"{cap(life)}. Weekends: {', '.join(hobby_set)}. Taste: {taste}. "
               f"On AI they are {ai}. Hot take: \"{hot}\".")
    elif template == 3:
        bio = (f"{name} ({age}, {role}, {city}) {vcap}. {cap(tenure)}. "
               f"Setup: {setup}. Outside work: {', '.join(hobby_set)}. "
               f"Currently stuck on {focus}. Hot take: \"{hot}\".")
    elif template == 4:
        bio = (f"{name} is the kind of {role} who {vcap}. {age}, based in {city}, {edu}. "
               f"{cap(life)} Hobbies: {', '.join(hobby_set)}. Taste: {taste}. "
               f"Stuck on {focus}. Hot take: \"{hot}\".")
    else:
        bio = (f"\"{hot}\" — {name}, {age}, {role} in {city}, says this a lot. "
               f"{cap(vcap)} {cap(setup)}. Off-hours: {', '.join(hobby_set)}. "
               f"Current pain: {focus}. Life: {life}.")
    return bio, hobby_set, taste_cats, voice, values, life, hot, setup


def build_bio_cn(rng, p, pools):
    name = p.get("name") or ""
    if not name:
        m = re.match(r"「(.*?)」|([^\s，。]{2,4})（", p.get("bio", ""))
        name = (m.group(1) or m.group(2)) if m else "他"
    age = rng.randint(24, 55)
    role = p.get("role", "工程师")
    city = p.get("culture", "某城市")
    edu = p.get("education", "自学")
    tenure = p.get("tenure", "混了几年")
    eco = p.get("ecosystem", "某块板子")
    focus = p.get("focus", "一个顽固的 bug")
    ai = p.get("ai_attitude", "务实")
    voice = pick(rng, pools["voice"])
    vcap = VOICE_CAP_CN.get(voice, voice)
    hobby_set = sample(rng, pools["hobbies"], rng.randint(2, 4))
    taste_cats = sample(rng, TASTE_KEYS, rng.randint(2, 3))
    taste = "；".join(f"{c}偏好{pick(rng, pools['taste'][c])}" for c in taste_cats)
    setup = pick(rng, SETUP_CN).format(eco=eco)
    life = pick(rng, pools["life"])
    values = pick(rng, pools["values"])
    hot = pick(rng, HOT_TAKE_CN)

    template = rng.randrange(5)
    if template == 0:
        bio = (f"{name}，{age}岁，{city}的{role}，{edu}，{tenure}。{vcap}。"
               f"{setup}。平时{('、'.join(hobby_set))}。{taste}。"
               f"眼下卡在{focus}。{life}。口头禅：「{hot}」")
    elif template == 1:
        bio = (f"{name}，{age}，{role}，在{city}。{vcap}。{values}。"
               f"{setup}。业余{('、'.join(hobby_set))}。{life}。"
               f"正在折腾{focus}。「{hot}」是他的态度。")
    elif template == 2:
        bio = (f"认识一下{name}——{age}岁，{role}，{city}。{vcap} "
               f"{setup}一直这么跑着。{life}。周末{('、'.join(hobby_set))}。"
               f"{taste}。对AI，{ai}。")
    elif template == 3:
        bio = (f"{name}（{age}岁，{role}，{city}）{vcap}。{tenure}。"
               f"{setup}。下班后{('、'.join(hobby_set))}。{life}。"
               f"卡在{focus}。「{hot}」")
    else:
        bio = (f"「{hot}」——{name}，{age}岁，{city}的{role}，常把这句话挂嘴边。"
               f"{vcap}。{setup}。业余{('、'.join(hobby_set))}。{life}。"
               f"眼下卡在{focus}。")
    return bio, hobby_set, taste_cats, voice, values, life, hot, setup


def upgrade(src, pools_en, pools_cn, out_path, region_filter=None):
    rows = json.load(open(src, encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows["personas"]
    rng = random.Random(20261211)
    result = []
    for p in rows:
        region = p.get("region", "foreign")
        if region_filter and region != region_filter:
            continue
        # 按 region 选池：国内用中文宽池，国外用英文宽池
        pools = pools_cn if region == "domestic" else pools_en
        if region == "domestic":
            bio, hobby_set, taste_cats, voice, values, life, hot, setup = build_bio_cn(rng, p, pools)
            content_habit_pool = ["只扫标题", "读长文", "先看评论", "直接翻源码", "只看图", "收藏慢慢看"]
        else:
            bio, hobby_set, taste_cats, voice, values, life, hot, setup = build_bio_en(rng, p, pools)
            content_habit_pool = ["read long-form writeups", "skim and ask pointed questions",
                                  "collect datasheets", "debug with logs", "watch teardown videos",
                                  "compare benchmarks", "lurk and upvote"]
        new = dict(p)
        new["personality"] = pick(rng, pools["personality"])
        new["hobbies"] = hobby_set
        new["taste"] = taste_cats
        new["voice"] = voice
        new["values"] = values
        new["life"] = life
        new["content_habit"] = pick(rng, content_habit_pool)
        new["hot_take"] = hot
        new["bio"] = bio
        new["prompt_line"] = (
            f"{new.get('role','?')} in {new.get('culture','?')}; {voice}; "
            f"hobbies: {', '.join(hobby_set[:2])}; current pain: {new.get('focus','?')}"
        )
        result.append(new)

    # dedupe ids kept; write
    json.dump(result, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # audit
    ids = {r["id"] for r in result}
    bios = {r["bio"] for r in result}
    pers = {r["personality"] for r in result}
    voices = {r["voice"] for r in result}
    print(f"{os.path.basename(out_path)}: {len(result)} people")
    print(f"  unique id={len(ids)} unique bio={len(bios)} ({len(bios)*100//len(result)}%)")
    print(f"  personality pool={len(pers)}  voice pool={len(voices)}")
    print(f"  hobbies per person: {min(len(r['hobbies']) for r in result)}-{max(len(r['hobbies']) for r in result)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--pools", required=True, help="English pools json")
    ap.add_argument("--pools-cn", required=True, help="Chinese pools json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--region", default=None)
    args = ap.parse_args()
    pools_en = load_pools(args.pools)
    pools_cn = load_pools(args.pools_cn)
    upgrade(args.src, pools_en, pools_cn, args.out, args.region)


if __name__ == "__main__":
    main()