"""Upgrade the AI-hater library: keep hate fields, refresh bio from wide pools."""
import json
import random
import re

POOLS = json.load(open("references/diversity-pools.json", encoding="utf-8"))
SRC = "references/persona-library-ai-hater.json"
OUT = "references/persona-library-ai-hater.json"

HOT = [
    "if you need a model to write it, you didn't learn it",
    "AI posts are just ads with extra steps",
    "the best comment quotes the datasheet",
    "grammar is not a substitute for having built the thing",
    "a human makes typos, a model makes patterns",
    "the model writes faster than anyone can verify",
    "show me the bench, not the paragraph",
    "slop scales, insight doesn't",
    "the em-dash is a fingerprint",
    "three perfect paragraphs and no schematic",
    "if it reads like a press release, it is one",
    "AI got good at sounding right, not being right",
    "the comments are where the humans live now",
    "every AI post has the same five sections",
    "originality is a load-bearing wall",
    "the tell is that nothing is ugly",
    "you can't prompt your way to a debugged board",
    "the model never burnt a finger",
    "I trust the person who admits the failure",
    "no logs, no opinion",
]
INTENSITY_LABEL = {
    1: "mildly suspicious",
    2: "openly skeptical",
    3: "annoyed by default",
    4: "actively hunting for AI slop",
    5: "a one-person AI-slop police",
}
VOICE_CAP = {
    "writes in lowercase with almost no punctuation": "types in lowercase, punctuation optional",
    "uses semicolons like a maniac": "uses semicolons like a maniac",
    "asks rhetorical questions in every reply": "answers with questions",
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

rng = random.Random(20261211)
rows = json.load(open(SRC, encoding="utf-8"))
out = []
for p in rows:
    age = rng.randint(24, 58)
    voice = rng.choice(POOLS["voice"])
    vcap = VOICE_CAP.get(voice, voice)
    hob = rng.sample(POOLS["hobbies"], rng.randint(2, 4))
    taste_keys = rng.sample(["music", "film", "books", "design", "food"], rng.randint(2, 3))
    taste = "; ".join(f"{k}: {rng.choice(POOLS['taste'][k])}" for k in taste_keys)
    life = rng.choice(POOLS["life"])
    hot = rng.choice(HOT)
    intensity = p.get("ai_hate_intensity", 3)
    label = INTENSITY_LABEL[intensity]
    trigger = p.get("trigger_line", "sees three perfect paragraphs and starts typing")
    targets = p.get("ai_hate_targets") or ["AI-written blog posts"]
    t0 = targets[0]
    t1 = targets[1] if len(targets) > 1 else "perfectly parallel bold lead-ins"
    role = p.get("role", "engineer")
    city = p.get("culture", "somewhere")
    edu = p.get("education", "self-taught")
    tenure = p.get("tenure", "around a while")
    ai = p.get("ai_attitude", "pragmatic")
    m = re.match(r"([A-Z][a-z]+(?: [A-Z][a-z]+)?) is a", p.get("bio", ""))
    name = m.group(1) if m else "They"

    tpl = rng.randrange(4)
    if tpl == 0:
        bio = (f"{name} is a {age}-year-old {role} in {city}, {edu}, {tenure}. "
               f"{vcap[0].upper() + vcap[1:]}. {label} about AI content — {trigger}. "
               f"Can spot {t0} from the first paragraph; {t1} is a red flag. "
               f"Hobbies: {', '.join(hob)}. Taste: {taste}. {life[0].upper() + life[1:]}. "
               f"Hot take: \"{hot}\".")
    elif tpl == 1:
        bio = (f"{age}, {role}, {city}. {vcap[0].upper() + vcap[1:]}. "
               f"{label} — {trigger}. Hates {t0} and {t1}. "
               f"Off-hours: {', '.join(hob)}. {taste}. {life[0].upper() + life[1:]}. "
               f"On AI: {ai}. Hot take: \"{hot}\".")
    elif tpl == 2:
        bio = (f"Meet a {role} in {city}, {age}, {edu}. {vcap[0].upper() + vcap[1:]}. "
               f"{label}: {trigger}. The tell, for them, is {t0}. "
               f"Weekends: {', '.join(hob)}. {life[0].upper() + life[1:]}. "
               f"Hot take: \"{hot}\".")
    else:
        bio = (f"\"{hot}\" — a {age}-year-old {role} in {city} says this a lot. "
               f"{vcap[0].upper() + vcap[1:]}. {label} about AI content; {trigger}. "
               f"Spotting {t0} is instant. Hobbies: {', '.join(hob)}. "
               f"{taste}. {life[0].upper() + life[1:]}. On AI: {ai}.")

    new = dict(p)
    new["personality"] = rng.choice(POOLS["personality"])
    new["hobbies"] = hob
    new["taste"] = taste_keys
    new["voice"] = voice
    new["values"] = rng.choice(POOLS["values"])
    new["life"] = life
    new["hot_take"] = hot
    new["bio"] = bio
    new["prompt_line"] = (f"{role} in {city}, {label} about AI; triggers on {t0}; "
                          f"{voice}; hobbies: {', '.join(hob[:2])}")
    out.append(new)

json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
bios = {r["bio"] for r in out}
pers = {r["personality"] for r in out}
voices = {r["voice"] for r in out}
print(f"AI haters: {len(out)} people")
print(f"  unique bio={len(bios)} ({len(bios)*100//len(out)}%)")
print(f"  personality pool={len(pers)}  voice pool={len(voices)}  hot_take pool={len({r['hot_take'] for r in out})}")