"""Export the main library's domain/platform/ecosystem distribution as a gen config."""
import json
from collections import Counter

rows = json.load(open("references/persona-library.json", encoding="utf-8"))
if isinstance(rows, dict):
    rows = rows["personas"]

domains = Counter(r.get("domain") for r in rows)
platforms = Counter(r.get("platform") for r in rows)
ecos = Counter(r.get("ecosystem") for r in rows)
regions = Counter(r.get("region") for r in rows)

print("regions:", dict(regions))
print(f"\ndomains ({len(domains)}):")
for k, v in domains.most_common(30):
    print(f"  {k:<28} {v}")
print(f"\nplatforms ({len(platforms)}):")
for k, v in platforms.most_common(20):
    print(f"  {k:<20} {v}")
print(f"\necosystems ({len(ecos)}):")
for k, v in ecos.most_common(20):
    print(f"  {k:<20} {v}")

# write a config stub with top domains
cfg = {
    "library_id": "main",
    "name": "main 20k library (v2)",
    "count": len(rows),
    "regions": dict(regions),
    "domains": dict(domains.most_common(40)),
    "platforms": dict(platforms.most_common(25)),
}
json.dump(cfg, open("references/domains/main-config.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\nsaved -> references/domains/main-config.json")