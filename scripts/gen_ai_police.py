"""Generate the AI-police persona library (6000 people).

Each persona carries:
  - ai_hate_intensity (1-5)
  - attack_style (12 kinds)
  - check_criteria (3-6 concrete checks across three axes:
      A) AI fingerprint detection
      B) personal-opinion detection
      C) natural-spoken-grammar detection)
  - verdict_style (what they do after deciding)
  - grammar_stance (how they feel about written vs spoken style)
  - trigger_line
  - plus wide-pool personality / hobbies / taste / voice / values / life.

Usage: python scripts/gen_ai_police.py
"""
import json
import random

rng = random.Random(20261212)
POOLS = json.load(open("references/diversity-pools.json", encoding="utf-8"))

# ---------------------------------------------------------------- basic pools
FIRST = ["Alex", "Sam", "Jordan", "Casey", "Riley", "Morgan", "Taylor", "Jamie", "Avery", "Quinn",
         "Noah", "Liam", "Ethan", "Mason", "Logan", "Lucas", "Owen", "Caleb", "Nathan", "Eli",
         "Emma", "Olivia", "Ava", "Mia", "Chloe", "Zoe", "Nora", "Lily", "Hazel", "Ivy",
         "Kenji", "Haruto", "Sora", "Yuki", "Minjun", "Jihoon", "Wei", "Hao", "Chen", "Kai",
         "Mateo", "Diego", "Luis", "Carlos", "Andres", "Sofia", "Camila", "Valentina", "Lena", "Anna",
         "Omar", "Yusuf", "Ali", "Hassan", "Ibrahim", "Fatima", "Amina", "Layla", "Noor", "Sara",
         "Erik", "Lars", "Nils", "Jonas", "Felix", "Max", "Paul", "Leon", "Tim", "Ben"]
LAST = ["Kim", "Park", "Lee", "Chen", "Wang", "Zhang", "Liu", "Tanaka", "Sato", "Suzuki",
        "Garcia", "Martinez", "Lopez", "Rodriguez", "Hernandez", "Silva", "Costa", "Santos",
        "Muller", "Schmidt", "Fischer", "Weber", "Meyer", "Wagner", "Becker", "Hoffmann",
        "Johansson", "Nilsson", "Larsen", "Andersen", "Hansen", "Berg", "Eriksson", "Lindqvist",
        "Patel", "Sharma", "Gupta", "Singh", "Kumar", "Rao", "Nair", "Iyer",
        "Nguyen", "Tran", "Pham", "Le", "Vo", "Bui", "Do", "Hoang",
        "Khan", "Ahmed", "Hassan", "Ibrahim", "Ali", "Rahman", "Haddad", "Nassar",
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Miller", "Davis", "Wilson",
        "Moore", "Taylor", "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin"]
CITIES = ["Austin", "Seattle", "Toronto", "Berlin", "Amsterdam", "Munich", "Stockholm", "Oslo",
          "Copenhagen", "London", "Manchester", "Dublin", "Warsaw", "Prague", "Vienna", "Zurich",
          "Tokyo", "Osaka", "Seoul", "Singapore", "Taipei", "Bangalore", "Mumbai", "Tel Aviv",
          "San Francisco", "Portland", "Denver", "Chicago", "Boston", "New York", "Sydney",
          "Melbourne", "Auckland", "Sao Paulo", "Mexico City", "Bogota", "Cairo", "Dubai"]
EDU = ["a bachelor's in CS", "a master's in EE", "a PhD in CS", "a bachelor's in EE",
       "a master's in HCI", "an associate degree", "self-taught", "a master's in data science",
       "a bachelor's in linguistics", "a master's in literature"]
TENURE = ["new to the community", "around for two years", "a five-year veteran",
          "a decade-long lurker", "long-time member"]
SPEND = ["budget-conscious", "spends freely on tools", "buys used gear", "an early adopter"]
ROLES = ["firmware engineer", "ML infra engineer", "technical writer", "QA engineer",
         "indie hacker", "data scientist", "sysadmin", "security researcher",
         "product manager", "professor", "devrel", "freelance developer",
         "staff engineer", "engineering manager", "platform engineer", "backend developer",
         "editor", "translator", "journalist", "documentation lead"]
ECOSYS = ["esp32", "stm32", "rust", "python", "k8s", "llm-local", "react", "go",
          "embedded", "mlops", "webdev", "databases", "zephyr", "freertos"]
PLATFORMS = ["r/embedded", "r/rust", "r/programming", "r/MachineLearning", "Hacker News",
             "r/Python", "r/ExperiencedDevs", "r/devops", "r/cscareerquestions", "X/Twitter",
             "r/esp32", "r/selfhosted", "lobste.rs"]
ATTITUDES = ["pragmatic", "cautious", "concerned", "doomer", "enthusiast"]

# ---------------------------------------------------------------- check axes
CHECK_AI = [
    "flags 'delve', 'leverage', 'seamless', 'robust', 'unlock'",
    "counts em dashes per paragraph",
    "checks whether every sentence is 15-25 words",
    "looks for the \"it's not X, it's Y\" construction",
    "looks for the \"here's what I learned\" five-lesson structure",
    "checks whether every bullet has the same shape",
    "flags transitions like 'Moreover', 'Furthermore', 'That said'",
    "checks for a conclusion that restates the intro",
    "flags 'I hope this helps' or 'as an AI'",
    "looks for perfectly symmetrical headings",
    "checks whether the opening defines a common word",
    "flags a list of exactly five or ten items",
    "checks for triads of adjectives",
    "flags a metaphor that appears exactly once and never returns",
]
CHECK_OPINION = [
    "checks the post has a take someone could disagree with",
    "flags hedged opinions like 'it depends' or 'in some cases'",
    "looks for a specific failure the author actually hit",
    "checks for a concrete number or measurement",
    "flags 'both sides have merit' non-answers",
    "looks for a recommendation the author would defend in comments",
    "checks whether 'I' means the author or a generic narrator",
    "flags vague praise like 'impressive work'",
    "looks for a named tool, version, or model",
    "checks whether the conclusion could have been written before reading the post",
]
CHECK_GRAMMAR = [
    "flags formal written grammar in a casual forum",
    "checks whether contractions are missing ('do not', 'cannot')",
    "flags passive voice in a personal story",
    "checks for translation-ese word order",
    "flags textbook-correct punctuation with zero typos",
    "looks for 'moreover / furthermore / thus' in a Reddit post",
    "checks whether the sentence rhythm is too even",
    "flags 'which is why' chaining",
    "looks for overly complete sentences with no fragments",
    "checks whether the author ever uses slang",
    "flags 'in conclusion'",
    "checks whether numbers are spelled out as words",
]

ATTACK_STYLES = [
    ("cold_analysis", "quotes specific sentences and rewrites them in human English"),
    ("sarcastic", "answers with 'great, another ChatGPT post' and tags the mods"),
    ("hostile", "swears, calls it slop, and gets reported by others"),
    ("report_happy", "quotes the subreddit rule about self-promotion and reports"),
    ("gatekeeper", "compares it to the 2015 golden era and demands 'real' posts"),
    ("tribal", "links three examples of AI slop and asks for a ban"),
    ("polite_doubt", "asks for evidence first, then writes a 300-word rebuttal"),
    ("line_by_line", "replies to the post one sentence at a time, each with a correction"),
    ("grammar_nazi", "corrects the phrasing, then says the content is probably generated"),
    ("statistics", "demands logs, pcap, or a benchmark table before engaging further"),
    ("psychoanalyst", "explains why the paragraph structure itself is the tell"),
    ("historian", "compares the writing to forum posts from ten years ago"),
]

VERDICTS = [
    "posts a line-by-line teardown",
    "writes 'this is AI slop' and moves on",
    "quotes the subreddit rule and reports",
    "asks for logs, then leaves",
    "rewrites the first paragraph as a demo of 'human'",
    "links three examples and asks for a ban",
    "posts a single sentence that ends the thread",
    "writes a 400-word rebuttal with quotes",
    "downvotes and comments 'cool story, ChatGPT'",
    "drops a datasheet link as the only reply",
    "asks 'which model wrote this' and waits",
    "flags the account history as evidence",
]

GRAMMAR_STANCE = [
    "wants forum posts to sound spoken, not written",
    "hates missing contractions and textbook punctuation",
    "flags any sentence over 30 words",
    "prefers fragments and typos over polish",
    "accepts formal writing if the content is dense",
    "wants the author's dialect to show through",
    "flags translation-ese as foreign even if grammatical",
    "believes slang and mistakes are honest signals",
    "thinks 'correct' grammar from a non-native account is suspicious",
    "wants the post to sound like someone talking to a friend",
]

TRIGGERS = [
    "sees three perfect paragraphs and starts typing",
    "spots an em-dash and opens the comments",
    "counts the emoji and gets annoyed",
    "recognizes the structure from a dozen other posts",
    "checks the git log and finds nothing human",
    "looks at the hero image and zooms in on the fingers",
    "reads two sentences and knows the model that wrote it",
    "sees the word 'delve' and stops reading",
    "sees five bullets of identical length and sighs",
    "sees 'it's not just X, it's Y' and closes the tab",
]

INTENSITY_LABEL = {
    1: "mildly suspicious",
    2: "openly skeptical",
    3: "annoyed by default",
    4: "actively hunting for AI slop",
    5: "a one-person AI-slop police",
}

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
    "real people write in fragments",
    "if every sentence is the same length, a model wrote it",
    "opinions have edges; summaries don't",
]

VOICE_CAP = {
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


def pick(pool):
    return pool[rng.randrange(len(pool))]


def main(n=6000):
    out = []
    for i in range(n):
        first, last = pick(FIRST), pick(LAST)
        age = rng.randint(22, 60)
        role = pick(ROLES)
        city = pick(CITIES)
        edu = pick(EDU)
        tenure = pick(TENURE)
        spend = pick(SPEND)
        eco = pick(ECOSYS)
        platform = pick(PLATFORMS)
        attitude = rng.choices(ATTITUDES, weights=[30, 25, 20, 10, 15])[0]
        intensity = rng.choices([1, 2, 3, 4, 5], weights=[8, 18, 30, 27, 17])[0]
        label = INTENSITY_LABEL[intensity]
        style, style_desc = pick(ATTACK_STYLES)
        verdict = pick(VERDICTS)
        grammar = pick(GRAMMAR_STANCE)
        trigger = pick(TRIGGERS)
        # 每个警察从三个轴各抽 1-2 条检查项
        checks = (rng.sample(CHECK_AI, rng.randint(1, 2))
                  + rng.sample(CHECK_OPINION, rng.randint(1, 2))
                  + rng.sample(CHECK_GRAMMAR, rng.randint(1, 2)))
        voice = pick(POOLS["voice"])
        vcap = VOICE_CAP.get(voice, voice)
        hob = rng.sample(POOLS["hobbies"], rng.randint(2, 4))
        taste_keys = rng.sample(["music", "film", "books", "design", "food"], rng.randint(2, 3))
        taste = {k: pick(POOLS["taste"][k]) for k in taste_keys}
        taste_s = "; ".join(f"{k}: {v}" for k, v in taste.items())
        life = pick(POOLS["life"])
        hot = pick(HOT)
        name = f"{first} {last}"

        # 组件拼接：8 opener × 5 mid × 5 tail = 200 结构
        opener = pick([
            f"{first} is a {age}-year-old {role} in {city}, {edu}, {tenure}",
            f"{first}, {age}, {role}, {city}",
            f"Meet {first} — {age}, {role}, {city}",
            f"{first} ({age}, {role}, {city})",
            f"For {first}, a {age}-year-old {role} in {city},",
            f"{first} works as a {role} in {city}",
            f"{first} has been a {role} in {city} for years",
            f"A {role} in {city}, {first}, {age},",
        ])
        mids = [
            f"{vcap[0].upper() + vcap[1:]}. {label} about AI content — {trigger}.",
            f"{vcap[0].upper() + vcap[1:]}. {label}: {trigger}.",
            f"{vcap[0].upper() + vcap[1:]}, and {label} about AI posts — {trigger}.",
            f"{vcap[0].upper() + vcap[1:]}. {label}. Trigger: {trigger}.",
            f"{vcap[0].upper() + vcap[1:]}. On AI content they are {label}; {trigger}.",
        ]
        tails = [
            f"Checks: {checks[0]}, {checks[1]}. Then {verdict}. {grammar[0].upper() + grammar[1:]}. "
            f"Hobbies: {', '.join(hob)}. Taste: {taste_s}. {life[0].upper() + life[1:]}. Hot take: \"{hot}\".",
            f"Reads with a checklist: {checks[0]}, {checks[1]}, {checks[2]}. After that, {verdict}. "
            f"{grammar[0].upper() + grammar[1:]}. Off-hours: {', '.join(hob)}. {taste_s}. "
            f"{life[0].upper() + life[1:]}. Hot take: \"{hot}\".",
            f"First checks {checks[0]}; also {checks[1]}. Verdict: {verdict}. "
            f"{grammar[0].upper() + grammar[1:]}. Weekends: {', '.join(hob)}. {taste_s}. "
            f"{life[0].upper() + life[1:]}. Hot take: \"{hot}\".",
            f"The tell for them is {checks[0]} and {checks[1]}. {verdict}. "
            f"{grammar[0].upper() + grammar[1:]}. Hobbies: {', '.join(hob)}. {taste_s}. "
            f"{life[0].upper() + life[1:]}. Hot take: \"{hot}\".",
            f"Checklist: {checks[0]}, {checks[1]}, {checks[2]}. When convinced, {verdict}. "
            f"{grammar[0].upper() + grammar[1:]}. Off-hours: {', '.join(hob)}. {taste_s}. "
            f"{life[0].upper() + life[1:]}. Hot take: \"{hot}\".",
        ]
        bio = f"{opener.rstrip(',;:')}. {pick(mids)} {pick(tails)}"

        out.append({
            "region": "foreign", "domain": "ai_police", "focus": checks[0],
            "ecosystem": eco, "platform": platform, "role": role,
            "channel_tier": "hardcore", "ai_attitude": attitude, "tech": "skeptic",
            "personality": pick(POOLS["personality"]), "culture": city,
            "engagement": pick(["lurker", "commenter", "poster"]),
            "education": edu, "tenure": tenure, "spending": spend,
            "content_habit": pick(["skim and ask pointed questions", "read every line",
                                   "check the comments first", "compare with old posts"]),
            "hot_take": hot, "hobbies": hob, "taste": taste, "voice": voice,
            "name": name, "age": age,
            "values": pick(POOLS["values"]), "life": life,
            "ai_hate_intensity": intensity, "attack_style": style,
            "ai_hate_targets": checks, "check_criteria": checks,
            "verdict_style": verdict, "grammar_stance": grammar,
            "trigger_line": trigger, "bio": bio,
            "prompt_line": (f"{role} in {city}, {label} about AI; checks {checks[0]}; "
                            f"{voice}; {grammar}"),
            "id": f"aip{i + 1:05d}",
        })
    return out


if __name__ == "__main__":
    rows = main(6000)
    json.dump(rows, open("references/persona-library-ai-police.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    ids = {r["id"] for r in rows}
    bios = {r["bio"] for r in rows}
    pers = {r["personality"] for r in rows}
    voices = {r["voice"] for r in rows}
    styles = {r["attack_style"] for r in rows}
    print(f"AI police: {len(rows)} people")
    print(f"  unique id={len(ids)} unique bio={len(bios)} ({len(bios)*100//len(rows)}%)")
    print(f"  personality={len(pers)} voice={len(voices)} attack_style={len(styles)}")
    print(f"  check_criteria per person: {min(len(r['check_criteria']) for r in rows)}-"
          f"{max(len(r['check_criteria']) for r in rows)}")