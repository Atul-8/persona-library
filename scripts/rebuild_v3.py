"""Rebuild persona libraries v3: fix taste granularity, name/age fields,
Chinese name extraction, punctuation, and template balance.

Usage:
  python scripts/rebuild_v3.py <src.json> --out <out.json> [--kind main|iot|police]
"""
import argparse
import json
import random
import re

POOLS_EN = json.load(open("references/diversity-pools.json", encoding="utf-8"))
POOLS_CN = json.load(open("references/diversity-pools-cn.json", encoding="utf-8"))

TASTE_KEYS = ["music", "film", "books", "design", "food"]

HOT_EN = [
    "most benchmarks measure the wrong thing", "cheap hardware is underrated",
    "the datasheet is the only honest document", "good documentation beats clever code",
    "most 'solutions' are someone else's workaround", "the best tool is the one you've used for years",
    "half the specs on the box are fiction", "if it needs a cloud account, it's not yours",
    "reliability is a feature nobody markets", "the hard part is always power, heat, or timing",
    "you learn more from one failed build than ten tutorials", "nobody reads the errata until it bites",
    "a 5-dollar fix beats a 500-dollar replacement", "the community docs are better than the official ones",
    "everything works until you add the second device", "the first 80% is easy, the last 20% is the job",
    "measure twice, flash once", "if you can't explain it, you don't understand it yet",
    "most bugs are power or ground", "the firmware you ship is the one you can debug",
    "hardware fails in ways software can't", "the schematic lies more often than the datasheet",
    "a clean build log is a luxury", "every supplier has a surprise batch",
    "the BOM is where projects go to die", "shipping beats polishing",
    "the best feature is the one you can remove", "if it works, don't touch it",
    "version control is for humans, not for firmware", "the second prototype is the real design",
]
HOT_CN = [
    "便宜的东西往往够用", "大部分参数是写给采购看的", "手册才是唯一诚实的文档",
    "文档写得好比代码写得巧重要", "很多所谓方案就是别人的绕路", "用熟了的老工具最好用",
    "标称值一半是虚的", "要联网账户的东西都不是你的", "稳定性没人营销但最值钱",
    "难点永远是电源、散热、时序", "一次失败比十篇教程有用", "没人看勘误表，直到被咬一口",
    "五块钱的修法胜过五百块的换新", "社区文档比官方文档靠谱", "一个器件好使，两个就开始玄学",
    "前八成容易，后两成才是活", "量两遍再焊", "讲不清楚就是没搞懂",
    "大多数 bug 是电源或地", "能调试的固件才是能发的固件", "原理图说谎比手册多",
    "干净的编译日志是奢侈品", "每个供应商都有一批惊喜", "BOM 是项目死掉的地方",
    "能发版就别打磨了", "最好的功能是能删掉的那个", "能跑就别碰",
    "版本控制是给人的，不是给固件的", "第二个原型才是真设计", "先让它跑起来，再让它好看",
]

VOICE_CAP_EN = {
    "writes in lowercase with almost no punctuation": "types in lowercase, punctuation optional",
    "uses semicolons like a maniac": "uses semicolons like a maniac",
    "asks rhetorical questions in every reply": "answers questions with questions",
    "starts every reply with 'actually'": "starts every reply with 'actually'",
    "types long paragraphs with no breaks": "writes walls of text",
    "uses emoji ironically": "uses emoji only ironically",
    "never uses emoji": "never uses emoji",
    "writes in bullet points even in chat": "writes in bullet points",
    "quotes the spec section by number": "quotes spec sections by number",
    "answers with a single link": "answers with a single link",
    "answers with a single word": "answers with one word",
    "opens with 'not sure why everyone...'": "opens with 'not sure why everyone…'",
    "uses 'imo' and 'tbh' constantly": "sprinkles 'imo' and 'tbh'",
    "writes in all lowercase but perfect grammar": "lowercase but perfect grammar",
    "uses ellipses... a lot...": "uses ellipses... a lot...",
    "capitalizes Every Important Word": "Capitalizes Every Important Word",
    "writes like a telegram, short and clipped": "writes clipped and short",
    "swears casually, never aggressively": "swears casually",
    "polite to a fault, then devastating": "polite until the last sentence",
    "uses analogies from their day job": "uses work analogies",
    "writes in British English, spells things oddly": "spells things Britishly",
    "writes in American English, mocks British spelling": "mocks British spelling",
    "uses 'kindly' sarcastically": "uses 'kindly' sarcastically",
    "ends most sentences with a question": "ends with questions",
    "tells stories in the present tense": "tells stories in present tense",
    "writes in third person about themselves": "third person about themselves",
    "uses a lot of parentheticals (like this)": "loves parentheticals",
    "uses footnotes in forum posts": "footnotes forum posts",
    "writes long, then edits to half": "writes long, posts half",
    "leaves typos on purpose to seem human": "leaves the odd typo",
}
VOICE_CAP_CN = {
    "全是短句，一句一行": "一句一行", "爱用省略号……": "爱用省略号", "爱用感叹号！": "爱用感叹号",
    "爱用波浪号~": "爱用波浪号", "爱用括号补充（像这样）": "爱用括号补充", "爱用网络梗": "三句一个梗",
    "爱用古语": "爱用古语", "爱用成语": "爱用成语", "爱用比喻": "爱打比方", "爱用反问": "爱反问",
    "爱先结论后解释": "先说结论", "爱先铺垫后结论": "先铺垫后结论", "爱列一二三": "爱列一二三",
    "爱发长段落": "爱发大段", "爱发一句话": "常只发一句", "爱用 emoji": "爱用 emoji",
    "从不用 emoji": "不用 emoji", "爱用颜文字": "爱用颜文字", "爱用表情包": "爱发表情包",
    "爱引用他人": "爱引用", "爱引用数据": "爱引数据", "爱自嘲": "爱自嘲", "爱怼人": "爱怼人",
    "爱阴阳怪气": "爱阴阳怪气", "爱讲道理": "爱讲道理", "爱讲故事": "爱讲故事", "爱讲段子": "爱讲段子",
    "爱用方言词": "爱夹方言", "爱夹杂英文": "爱夹英文", "爱用书面语": "爱用书面语", "爱用口语": "全口语",
    "爱用专业术语": "爱用术语", "爱用大白话": "全大白话", "爱用缩写": "爱用缩写", "爱用拼音": "爱用拼音",
    "爱用火星文": "爱用火星文", "只回一个字": "只回一个字", "只发链接": "只发链接",
    "只发表情": "只发表情", "从不回复": "很少回复",
}


CULTURAL_KW = ["青铜", "玉", "瓷", "窑", "碑", "篆", "戏曲", "京剧", "昆曲", "评剧", "木偶",
               "皮影", "刺绣", "织锦", "缂丝", "拓", "古籍", "碑帖", "书法", "国画", "印章",
               "篆刻", "茶道", "香道", "花道", "下棋", "观鸟", "象棋", "围棋"]


def pick_hobbies_cn(rng, p, n):
    # 优先用分类组（hobbies_by_category），避免技术领域抽到文物/戏曲类
    groups = POOLS_CN.get("hobbies_by_category")
    domain = str(p.get("domain", ""))
    if groups:
        if any(k in domain for k in ("culture", "collect", "art", "history", "antique")):
            pool = groups.get("culture", []) + groups.get("life", [])
        else:
            pool = groups.get("tech", []) + groups.get("life", [])
        if pool:
            return rng.sample(pool, min(n, len(pool)))
    return rng.sample(POOLS_CN["hobbies"], min(n, len(POOLS_CN["hobbies"])))


def pick(rng, pool):
    return pool[rng.randrange(len(pool))]


def extract_name_en(bio):
    m = re.match(r"([A-Z][a-z]+(?: [A-Z][a-z]+)?) is a", bio)
    if m:
        return m.group(1)
    m = re.match(r"Meet ([A-Z][a-z]+(?: [A-Z][a-z]+)?)", bio)
    if m:
        return m.group(1)
    m = re.match(r'"(.{5,60})" — ([A-Z][a-z]+)', bio)
    if m:
        return m.group(2)
    m = re.match(r"([A-Z][a-z]+(?: [A-Z][a-z]+)?), \d+", bio)
    if m:
        return m.group(1)
    return None


def extract_name_cn(bio):
    # 「...」——这是小何常说的话
    m = re.search(r"这是([^\s，。的]{2,4}?)常说的话", bio)
    if m:
        return m.group(1)
    # 小许，58岁
    m = re.match(r"([^\s，。「」]{2,4})，\d+岁", bio)
    if m:
        return m.group(1)
    # 陈姐（26岁，南京）
    m = re.match(r"([^\s，。「」]{2,4})（\d+岁", bio)
    if m:
        return m.group(1)
    # 认识一下小许——32岁
    m = re.match(r"认识一下([^\s，。「」]{2,4}?)——", bio)
    if m:
        return m.group(1)
    # 「...」——小许，58岁
    m = re.match(r"「[^」]*」——([^\s，。「」]{2,4})，", bio)
    if m:
        return m.group(1)
    return None


def make_taste(rng, pools):
    keys = rng.sample(TASTE_KEYS, rng.randint(2, 3))
    return {k: pick(rng, pools["taste"][k]) for k in keys}


OPENERS_EN = [
    "{name} is a {age}-year-old {role} in {city}, {edu}",
    "{name}, {age}, {role}, {city}",
    "Meet {name} — {age}, {role}, {city}",
    "{name} ({age}, {role}, {city})",
    "Ask {name} about {focus} and you get a {age}-year-old {role} in {city}",
    "For {name}, a {age}-year-old {role} based in {city},",
    "{name} works as a {role} in {city}",
    "{name} has been a {role} in {city} for years",
    "A {role} in {city}, {name}, {age},",
    "{name} calls {city} home and {role} a job",
]
MID_EN = [
    "{vcap}. Runs {setup}.",
    "{vcap}. The bench has {setup}.",
    "{vcap}, and keeps {setup} alive.",
    "{vcap}. Setup: {setup}.",
    "{vcap}. {setup} takes up the shelf.",
]
TAIL_EN = [
    "Off-hours: {hob}. Taste: {taste}. Stuck on {focus}. {life}. Hot take: \"{hot}\".",
    "Hobbies: {hob}. {taste}. Current pain: {focus}. {life}. \"{hot}\" is the standing opinion.",
    "Weekends: {hob}. {taste}. {life}. Currently {focus}. Hot take: \"{hot}\".",
    "Also into {hob}. {taste}. {life}. The ongoing problem is {focus}. Hot take: \"{hot}\".",
    "{taste}. Hobbies: {hob}. {life}. Stuck on {focus}. Hot take: \"{hot}\".",
]
OPENERS_CN = [
    "{name}，{age}岁，{city}的{role}，{edu}",
    "{name}，{age}，{role}，在{city}",
    "认识一下{name}——{age}岁，{role}，{city}",
    "{name}（{age}岁，{role}，{city}）",
    "问{name}关于{focus}的事，会得到一个{city}的{age}岁{role}",
    "对{name}来说，{city}的{age}岁{role}就是全部身份",
    "{name}在{city}，是{role}",
    "{name}干{role}有些年头了，人在{city}",
    "{city}的{role}{name}，{age}岁",
    "{name}住在{city}，干{role}这行",
]
MID_CN = [
    "{vcap}。{setup}。",
    "{vcap}。{setup}就在那儿。",
    "{vcap}，{setup}就是全部家当。",
    "{vcap}。家里{setup}。",
    "{vcap}。{setup}占了一个角落。",
]
TAIL_CN = [
    "业余{hob}。{taste}。卡在{focus}。{life}。口头禅：「{hot}」",
    "爱好{hob}。{taste}。眼下{pain}。{life}。「{hot}」",
    "周末{hob}。{taste}。{life}。正在折腾{focus}。「{hot}」",
    "还喜欢{hob}。{taste}。{life}。卡在{focus}。口头禅：「{hot}」",
    "{taste}。爱好{hob}。{life}。卡在{focus}。「{hot}」",
]


def build_en(rng, p, pools, name):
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
    hob = rng.sample(pools["hobbies"], rng.randint(2, 4))
    taste = make_taste(rng, pools)
    taste_s = "; ".join(f"{k}: {v}" for k, v in taste.items())
    setup = pick(rng, [
        f"a bench built around {eco}", f"a {eco} setup that mostly works",
        f"three {eco} boards in various states", f"a {eco} pile they keep meaning to organize",
        f"a dedicated {eco} corner of the flat", f"a shoebox of {eco} modules",
    ])
    life = pick(rng, pools["life"])
    values = pick(rng, pools["values"])
    hot = pick(rng, HOT_EN)

    # 组件拼接：开头 10 种 × 中段 5 种 × 收尾 5 种 = 250 种结构
    opener = pick(rng, OPENERS_EN).format(name=name, age=age, role=role, city=city,
                                          edu=edu, focus=focus).rstrip(",;:")
    mid = pick(rng, MID_EN).format(vcap=vcap[0].upper() + vcap[1:], setup=setup)
    tail = pick(rng, TAIL_EN).format(hob=", ".join(hob), taste=taste_s, focus=focus,
                                     life=life[0].upper() + life[1:], hot=hot)
    bio = f"{opener}. {mid} {tail}"
    if rng.random() < 0.3:
        bio += f" Believes {values}."
    return bio, age, hob, taste, voice, values, life, hot


def build_cn(rng, p, pools, name):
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
    hob = pick_hobbies_cn(rng, p, rng.randint(2, 4))
    taste = make_taste(rng, pools)
    taste_s = "，".join(f"{k}偏好{v}" for k, v in taste.items())
    setup = pick(rng, [
        f"一个以 {eco} 为核心的工作台", f"一套勉强能跑的 {eco} 方案",
        f"三块 {eco} 的板子，状态各不相同", f"一堆 {eco} 的东西，一直想整理",
        f"腾出的一角，全是 {eco}", f"一盒子 {eco} 模块",
    ])
    life = pick(rng, pools["life"])
    values = pick(rng, pools["values"])
    hot = pick(rng, HOT_CN)

    # 组件拼接：开头 10 种 × 中段 5 种 × 收尾 5 种 = 250 种结构
    opener = pick(rng, OPENERS_CN).format(name=name, age=age, role=role, city=city,
                                          edu=edu, focus=focus).rstrip("，；：")
    mid = pick(rng, MID_CN).format(vcap=vcap, setup=setup)
    tail = pick(rng, TAIL_CN).format(hob="、".join(hob), taste=taste_s, focus=focus,
                                     life=life, pain=focus, hot=hot)
    bio = f"{opener}。{mid}{tail}"
    if rng.random() < 0.3:
        bio += f"相信{values}。"
    return bio, age, hob, taste, voice, values, life, hot


CN_SURNAMES = ["王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴", "徐", "孙", "胡",
               "朱", "高", "林", "何", "郭", "马", "罗", "梁", "宋", "郑", "谢", "韩", "唐",
               "冯", "于", "董", "萧", "程", "曹", "袁", "邓", "许", "傅", "沈", "曾", "彭",
               "吕", "苏", "卢", "蒋", "蔡", "贾", "丁", "魏", "薛", "叶", "阎", "余", "潘",
               "杜", "戴", "夏", "钟", "汪", "田", "任", "姜", "范", "方", "石", "姚", "谭"]
CN_GIVEN = ["鹏", "杰", "涛", "磊", "峰", "斌", "勇", "军", "伟", "强", "刚", "毅", "超",
            "凯", "晨", "阳", "浩", "宇", "轩", "睿", "昊", "然", "铭", "博", "文", "武",
            "静", "敏", "丽", "娜", "婷", "雪", "琳", "颖", "倩", "梅", "兰", "霞", "娟",
            "琪", "瑶", "萱", "涵", "悦", "欣", "怡", "蕾", "薇", "露", "菲", "蕾", "蓉",
            "子涵", "子轩", "一鸣", "建华", "建国", "志强", "海涛", "晓明", "小燕", "小雨",
            "文博", "思远", "安然", "若溪", "清扬", "锦程", "浩然", "星辰", "启明", "承宇"]
EN_FIRST = ["Alex", "Sam", "Jordan", "Casey", "Riley", "Morgan", "Taylor", "Jamie", "Avery",
            "Quinn", "Noah", "Liam", "Ethan", "Mason", "Logan", "Lucas", "Owen", "Caleb",
            "Nathan", "Eli", "Emma", "Olivia", "Ava", "Mia", "Chloe", "Zoe", "Nora", "Lily",
            "Hazel", "Ivy", "Kenji", "Haruto", "Sora", "Yuki", "Minjun", "Jihoon", "Wei", "Hao",
            "Chen", "Kai", "Mateo", "Diego", "Luis", "Carlos", "Andres", "Sofia", "Camila",
            "Valentina", "Lena", "Anna", "Omar", "Yusuf", "Ali", "Hassan", "Ibrahim", "Fatima",
            "Amina", "Layla", "Noor", "Sara", "Erik", "Lars", "Nils", "Jonas", "Felix", "Max",
            "Paul", "Leon", "Tim", "Ben", "Tomas", "Ravi", "Arjun", "Priya", "Anya", "Mila",
            "Theo", "Hugo", "Iris", "Maya", "Rosa", "Felix", "Otto", "Emil", "Freya", "Astrid"]
EN_LAST = ["Kim", "Park", "Lee", "Chen", "Wang", "Zhang", "Liu", "Tanaka", "Sato", "Suzuki",
           "Garcia", "Martinez", "Lopez", "Rodriguez", "Hernandez", "Silva", "Costa", "Santos",
           "Muller", "Schmidt", "Fischer", "Weber", "Meyer", "Wagner", "Becker", "Hoffmann",
           "Johansson", "Nilsson", "Larsen", "Andersen", "Hansen", "Berg", "Eriksson", "Lindqvist",
           "Patel", "Sharma", "Gupta", "Singh", "Kumar", "Rao", "Nair", "Iyer", "Nguyen", "Tran",
           "Pham", "Le", "Vo", "Bui", "Do", "Hoang", "Khan", "Ahmed", "Hassan", "Ibrahim",
           "Rahman", "Haddad", "Nassar", "Smith", "Johnson", "Williams", "Brown", "Jones",
           "Miller", "Davis", "Wilson", "Moore", "Anderson", "Thomas", "Jackson", "White",
           "Harris", "Martin", "Thompson", "Lewis", "Walker", "Hall", "Allen", "Young", "King",
           "Wright", "Scott", "Green", "Baker", "Adams", "Nelson", "Hill", "Campbell", "Mitchell"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("--out", required=True)
    ap.add_argument("--seed", type=int, default=20261213,
                    help="random seed; MUST differ between libraries to avoid cross-library twins")
    args = ap.parse_args()

    rows = json.load(open(args.src, encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows["personas"]
    rng = random.Random(args.seed)
    out = []
    for p in rows:
        region = p.get("region", "foreign")
        if region == "domestic":
            name = extract_name_cn(p.get("bio", "")) or (pick(rng, CN_SURNAMES) + pick(rng, CN_GIVEN))
            bio, age, hob, taste, voice, values, life, hot = build_cn(rng, p, POOLS_CN, name)
            habit = pick(rng, ["只扫标题", "读长文", "先看评论", "直接翻源码", "只看图", "收藏慢慢看"])
        else:
            name = extract_name_en(p.get("bio", "")) or f"{pick(rng, EN_FIRST)} {pick(rng, EN_LAST)}"
            bio, age, hob, taste, voice, values, life, hot = build_en(rng, p, POOLS_EN, name)
            habit = pick(rng, ["read long-form writeups", "skim and ask pointed questions",
                               "collect datasheets", "debug with logs", "watch teardown videos",
                               "compare benchmarks", "lurk and upvote"])
        new = dict(p)
        new["name"] = name
        new["age"] = age
        new["personality"] = pick(rng, (POOLS_CN if region == "domestic" else POOLS_EN)["personality"])
        new["hobbies"] = hob
        new["taste"] = taste
        new["voice"] = voice
        new["values"] = values
        new["life"] = life
        new["content_habit"] = habit
        new["hot_take"] = hot
        new["bio"] = bio
        new["prompt_line"] = (f"{new.get('role','?')} in {new.get('culture','?')}; {voice}; "
                              f"hobbies: {', '.join(hob[:2])}; pain: {new.get('focus','?')}")
        out.append(new)

    json.dump(out, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = len(out)
    print(f"{args.out}: {n} people")
    print(f"  unique bio={len({r['bio'] for r in out})} ({len({r['bio'] for r in out})*100//n}%)")
    print(f"  taste combos={len({tuple(sorted(r['taste'].items())) for r in out})}")
    print(f"  names={len({r['name'] for r in out})}")
    lens = sorted(len(r["bio"].split()) for r in out)
    print(f"  bio words p10={lens[n//10]} median={lens[n//2]} p90={lens[n*9//10]}")


if __name__ == "__main__":
    main()
