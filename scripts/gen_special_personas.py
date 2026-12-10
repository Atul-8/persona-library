"""Generate two specialized persona libraries:

1. references/persona-library-ai-hater.json  — 3000 people, varying degrees of
   AI-content allergy (articles / grammar / formatting / images / git commits),
   who turn into hostile critics once they detect AI involvement.

2. references/persona-library-iot.json       — 6000 people in IoT / smart-home:
   Zigbee, Thread/Matter, sensors, ESPHome, low-power, Home Assistant.

Usage: python scripts/gen_special_personas.py
"""
import json
import os
import random

rng = random.Random(20261211)

# ---------------------------------------------------------------- shared pools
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
        "Moore", "Taylor", "Anderson", "Thomas", "Jackson", "White", "Harris", "Martin",
        "Thompson", "Garcia", "Clark", "Lewis", "Walker", "Hall", "Allen", "Young"]
CITIES = ["Austin", "Seattle", "Toronto", "Berlin", "Amsterdam", "Munich", "Stockholm", "Oslo",
          "Copenhagen", "London", "Manchester", "Dublin", "Warsaw", "Prague", "Vienna", "Zurich",
          "Tokyo", "Osaka", "Seoul", "Singapore", "Taipei", "Bangalore", "Mumbai", "Tel Aviv",
          "San Francisco", "Portland", "Denver", "Chicago", "Boston", "New York", "Sydney",
          "Melbourne", "Auckland", "Sao Paulo", "Mexico City", "Bogota", "Cairo", "Dubai"]
EDU = ["a bachelor's in CS", "a master's in EE", "a PhD in CS", "a bachelor's in EE",
       "a master's in HCI", "an associate degree", "self-taught", "a master's in data science"]
TENURE = ["new to the community", "around for two years", "a five-year veteran",
          "a decade-long lurker", "long-time member"]
SPEND = ["budget-conscious", "spends freely on tools", "buys used gear", "an early adopter"]

# ======================================================= LIB A: AI haters
AI_ROLES = ["firmware engineer", "ML infra engineer", "technical writer", "QA engineer",
            "indie hacker", "data scientist", "sysadmin", "security researcher",
            "product manager", "professor", "devrel", "freelance developer",
            "staff engineer", "engineering manager", "platform engineer", "backend developer"]
AI_ECOSYS = ["esp32", "stm32", "rust", "python", "k8s", "llm-local", "react", "go",
             "embedded", "mlops", "webdev", "databases"]
AI_PLATFORMS = ["r/embedded", "r/rust", "r/programming", "r/MachineLearning", "Hacker News",
                "r/Python", "r/ExperiencedDevs", "r/devops", "r/cscareerquestions", "X/Twitter"]
AI_ATTITUDE = ["pragmatic", "cautious", "concerned", "doomer", "enthusiast"]

# what they hate, grouped by detection target
HATE_ARTICLE = ["AI-written blog posts with a perfect rhythm", "posts that read like a Medium essay",
                "the 'here is what I learned' structure with five tidy lessons",
                "articles that open with a dictionary definition",
                "blog posts with a conclusion that restates the intro"]
HATE_GRAMMAR = ["sentences that all have the same length", "flawless grammar from an account that claims to be ESL",
                "em-dash punchlines in every paragraph", "triads of adjectives everywhere",
                "the word 'leverage' in a technical post", "'seamlessly' used twice in one paragraph"]
HATE_FORMAT = ["bullet lists that are too clean", "perfectly parallel bold lead-ins",
               "emoji sprinkled in technical writeups", "a header every two sentences",
               "tables that are suspiciously well aligned", "numbered lists with 10 items only"]
HATE_IMAGE = ["AI-generated product photos", "hero images with six fingers",
              "perfectly symmetrical renders", "obviously AI diagrams with gibberish labels",
              "AI art on a hardware post", "the same Midjourney gradient sky"]
HATE_GIT = ["commit messages like 'feat: add comprehensive implementation'",
            "a repo history where every commit is the same size",
            "READMEs that read like marketing copy", "issues written by robots",
            "a codebase with no typo anywhere", "PR descriptions with a summary table"]

HATE_STYLES = [
    ("polite_doubt", "asks for evidence first, then writes a 300-word rebuttal with quotes"),
    ("sarcastic", "answers with 'great, another ChatGPT post' and tags the mods"),
    ("hostile", "swears, calls it slop, and gets reported by others"),
    ("report_happy", "quotes the subreddit rule about self-promotion and reports"),
    ("cold_analysis", "quotes specific sentences and rewrites them in human English"),
    ("gatekeeper", "compares it to the 2015 golden era and demands 'real' posts"),
    ("tribal", "links three examples of AI slop and asks for a ban"),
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
]

# ======================================================= LIB B: IoT
IOT_DOMAINS = {
    "zigbee": {
        "eco": ["zigbee2mqtt", "zha", "zigbee", "cc2652", "sonoff-zigbee", "tuya-zigbee"],
        "focus": ["end device dropping off the mesh", "coordinator firmware flashing",
                  "router table instability", "OTA image rollback", "pairing a stubborn sensor",
                  "channel interference with Wi-Fi", "bindings that stop working after a restart",
                  "battery reporting stuck at 100%", "rejoin storms after a power cut",
                  "custom converter for an unsupported device", "group binding delays",
                  "mesh hop latency", "install code pairing failures",
                  "end device leaving without a leave notification", "Zigbee channel 15 vs Wi-Fi channel 1"],
    },
    "thread_matter": {
        "eco": ["openthread", "matter", "thread", "tbr", "homekit", "otbr"],
        "focus": ["Border Router multicast forwarding", "Matter commissioning fails after a reboot",
                  "Thread network partitions", "SRP registration timeouts",
                  "Matter cluster attribute staleness", "IPv6 prefix changes after router restart",
                  "Apple Home not seeing Matter devices", "Thread credentials migration",
                  "OTA over Thread reliability", "mDNS discovery in multi-VLAN setups",
                  "commissioning window expiry", "Border Router packet loss under load"],
    },
    "esphome": {
        "eco": ["esphome", "esp32", "esp8266", "esp32-c5", "homeassistant"],
        "focus": ["deep sleep reconnect tax", "API timeouts after Wi-Fi roam",
                  "OTA updates failing on a weak AP", "BLE proxy lag", "I2C bus lockups",
                  "YAML secret management", "captive portal setup flow",
                  "battery sensor deep sleep current", "UART parsing broken by a library update",
                  "GPIO strapping pin conflicts", "flash wear from logging",
                  "ESP32-C5 5GHz association", "mqtt retained message storms",
                  "brownout on a cheap USB supply", "deep sleep wake time drift"],
    },
    "sensors": {
        "eco": ["bme680", "sht45", "mmwave", "pir", "ads1115", "ina219", "dht22", "scd41"],
        "focus": ["sensor calibration drift", "I2C address conflicts on a shared bus",
                  "ADC noise from a switching supply", "mmWave false positives from a fan",
                  "PIR warm-up latency", "humidity sensor condensation",
                  "CO2 sensor baseline drift", "shunt resistor temperature error",
                  "sensor enclosure thermal lag", "long cable capacitance on I2C",
                  "multiplexer switching artifacts", "sensor aging after two years"],
    },
    "home_automation": {
        "eco": ["homeassistant", "hubitat", "smartthings", "node-red", "homekit"],
        "focus": ["automation race conditions", "restarting HA loses device state",
                  "Zigbee group state sync", "scene transitions flapping",
                  "presence detection false negatives", "template sensor recursion",
                  "automation debugging without logs", "backup and restore across versions",
                  "dashboards that slow to a crawl", "device renames breaking automations",
                  "notification storms", "time-based triggers during DST changes"],
    },
    "low_power": {
        "eco": ["esp32", "zigbee", "nrf52", "stm32l4", "esphome"],
        "focus": ["battery life prediction drift", "sleep current measured vs datasheet",
                  "wake-up latency budget", "reconnection tax on Wi-Fi", "brown-out detection at low battery",
                  "solar harvester sizing", "supercap vs coin cell", "cold temperature capacity loss",
                  "measuring microamps without a lab supply", "duty cycle vs reporting interval"],
    },
}

IOT_ROLES = ["hardware tinkerer", "firmware engineer", "home automation enthusiast",
             "maker", "industry professional", "maintainer", "student", "lurker",
             "hardcore enthusiast", "indie maker", "skeptic/critic", "casual normie"]
IOT_PLATFORMS = ["r/homeassistant", "r/esp32", "r/Zigbee", "r/HomeKit", "r/smarthome",
                 "r/esp8266", "r/embedded", "HA Community", "ESPHome Discord", "Z2M GitHub",
                 "r/Hubitat", "r/electronics"]
IOT_ATTITUDE = ["pragmatic", "cautious", "enthusiast", "concerned"]
PERSONALITY = ["easygoing", "blunt", "detail-obsessed", "patient", "impatient", "helpful",
               "skeptical", "curious", "grumpy", "enthusiastic"]
CONTENT_HABIT = ["read long-form writeups", "skim and ask pointed questions",
                 "collect datasheets", "debug with logs", "watch teardown videos",
                 "compare benchmarks", "lurk and upvote"]
HOT_TAKE = ["cheap hardware is underrated", "most battery claims are marketing",
            "Wi-Fi is the wrong tool for battery devices", "Zigbee is not dead",
            "Thread is overrated", "Home Assistant is the only sane hub",
            "sensors are the hard part, not radios", "deep sleep is a footgun",
            "mesh is a lie above 30 devices", "OTA is the real reliability test"]


def pick(pool):
    return pool[rng.randrange(len(pool))]


def name():
    return f"{pick(FIRST)} {pick(LAST)}"


def gen_ai_haters(n=3000):
    out = []
    styles = [s for s, _ in HATE_STYLES]
    style_desc = {k: v for k, v in HATE_STYLES}
    for i in range(n):
        first = pick(FIRST)
        last = pick(LAST)
        intensity = rng.choices([1, 2, 3, 4, 5], weights=[10, 20, 30, 25, 15])[0]
        targets = rng.sample(
            HATE_ARTICLE + HATE_GRAMMAR + HATE_FORMAT + HATE_IMAGE + HATE_GIT,
            k=rng.randint(3, 6),
        )
        style = pick(styles)
        role = pick(AI_ROLES)
        city = pick(CITIES)
        age = rng.randint(22, 58)
        edu = pick(EDU)
        tenure = pick(TENURE)
        spend = pick(SPEND)
        eco = pick(AI_ECOSYS)
        platform = pick(AI_PLATFORMS)
        attitude = rng.choices(AI_ATTITUDE, weights=[35, 25, 20, 10, 10])[0]
        trigger = pick(TRIGGERS)

        intensity_label = {1: "mildly suspicious", 2: "openly skeptical", 3: "annoyed by default",
                           4: "actively hunting for AI slop", 5: "a one-person AI-slop police"}[intensity]
        bio = (
            f"{first} is a {age}-year-old {role} in {city}, {edu} and {tenure}. "
            f"On AI they are {attitude}, and on AI-generated content they are {intensity_label}: "
            f"{trigger}. They can spot {targets[0]} from the first paragraph, and {targets[1]} "
            f"is a personal red flag. Their hobby is {rng.choice(['mechanical keyboards', 'trail running', 'film photography', 'woodworking', 'chess', 'cycling', 'home brewing'])}. "
            f"On {platform} they {style_desc[style]}. Hot take: \"{rng.choice(['if you need a model to write it, you didn\'t learn it', 'AI posts are just ads with extra steps', 'the best comment is the one that quotes the datasheet', 'grammar is not a substitute for having built the thing'])}\". "
            f"Right now they are {rng.choice(['rewriting a README to sound human', 'getting a code review in before the model does', 'arguing about it in a comment thread'])}"
        )
        prompt_line = (f"{role} in {city}, {intensity_label} about AI content; "
                       f"triggers on {targets[0]}; responds {style_desc[style]}")
        out.append({
            "region": "foreign", "domain": "ai_skepticism", "focus": targets[0],
            "ecosystem": eco, "platform": platform, "role": role,
            "channel_tier": "hardcore", "ai_attitude": attitude, "tech": "skeptic",
            "personality": pick(PERSONALITY), "culture": city, "engagement": pick(["lurker", "commenter", "poster"]),
            "education": edu, "tenure": tenure, "spending": spend,
            "content_habit": pick(CONTENT_HABIT), "hot_take": "AI slop is everywhere",
            "ai_hate_intensity": intensity, "ai_hate_targets": targets,
            "attack_style": style, "trigger_line": trigger,
            "bio": bio, "prompt_line": prompt_line,
            "id": f"ah{i + 1:05d}",
        })
    return out


def gen_iot(n=6000):
    # distribute domains with weights
    weights = {"zigbee": 1200, "thread_matter": 800, "esphome": 1200,
               "sensors": 1000, "home_automation": 1000, "low_power": 800}
    out = []
    idx = 0
    for domain, count in weights.items():
        cfg = IOT_DOMAINS[domain]
        for _ in range(count):
            first = pick(FIRST)
            last = pick(LAST)
            city = pick(CITIES)
            age = rng.randint(20, 62)
            edu = pick(EDU)
            tenure = pick(TENURE)
            spend = pick(SPEND)
            role = pick(IOT_ROLES)
            platform = pick(IOT_PLATFORMS)
            eco = pick(cfg["eco"])
            focus = pick(cfg["focus"])
            attitude = rng.choices(IOT_ATTITUDE, weights=[40, 30, 20, 10])[0]
            tech = rng.choices(["skeptic", "novice", "expert", "veteran"], weights=[30, 25, 30, 15])[0]
            hobby = pick(["3D printing", "soldering", "gardening", "cycling", "board games",
                          "photography", "woodworking", "sim racing", "ham radio", "mechanical keyboards"])
            # bio 里的设备描述必须与 domain 一致
            RIG = {
                "zigbee": "a Zigbee network with 40 devices",
                "thread_matter": "a Thread border router and three Matter plugs",
                "esphome": "an ESPHome fleet of twelve nodes",
                "sensors": "a shelf of I2C sensors on a shared bus",
                "home_automation": "a Home Assistant box in the closet",
                "low_power": "a battery-powered sensor rig they keep re-measuring",
            }
            bio = (
                f"{first} is a {age}-year-old {role} in {city}, {edu} and {tenure}. "
                f"They run {RIG[domain]}. "
                f"Their current headache is {focus}. "
                f"On AI they are {attitude}. They {pick(CONTENT_HABIT)} and spend weekends on {hobby}. "
                f"Hot take: \"{pick(HOT_TAKE)}\". "
                f"Right now they are {rng.choice(['chasing a battery drain', 'flashing coordinator firmware', 'rewriting YAML', 'measuring sleep current', 'debugging a sensor that drifts'])}"
            )
            prompt_line = (f"{role} in {city}, {domain} practitioner; current pain: {focus}; "
                           f"runs {eco} on {platform}; AI attitude: {attitude}")
            out.append({
                "region": "foreign", "domain": f"iot/{domain}", "focus": focus,
                "ecosystem": eco, "platform": platform, "role": role,
                "channel_tier": "hardcore" if role in ("hardware tinkerer", "firmware engineer", "maintainer") else "mainstream",
                "ai_attitude": attitude, "tech": tech, "personality": pick(PERSONALITY),
                "culture": city, "engagement": pick(["lurker", "commenter", "poster", "maintainer"]),
                "education": edu, "tenure": tenure, "spending": spend,
                "content_habit": pick(CONTENT_HABIT), "hot_take": pick(HOT_TAKE),
                "bio": bio, "prompt_line": prompt_line,
                "id": f"iot{idx + 1:05d}",
            })
            idx += 1
    return out


def audit(rows, label):
    ids = {r["id"] for r in rows}
    bios = {r["bio"] for r in rows}
    print(f"\n=== {label} ===")
    print(f"count={len(rows)}  unique_id={len(ids)}  unique_bio={len(bios)} "
          f"({len(bios) * 100 // len(rows)}%)")
    empty = [k for k in rows[0] if any(not r.get(k) for r in rows)]
    print(f"empty fields: {empty or 'none'}")


def main():
    os.makedirs("references", exist_ok=True)
    haters = gen_ai_haters(3000)
    iot = gen_iot(6000)

    audit(haters, "AI haters")
    audit(iot, "IoT smart home")

    json.dump(haters, open("references/persona-library-ai-hater.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    json.dump(iot, open("references/persona-library-iot.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\nsaved -> references/persona-library-ai-hater.json")
    print("saved -> references/persona-library-iot.json")


if __name__ == "__main__":
    main()