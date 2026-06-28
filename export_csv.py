"""
Step 5: Export citation data to CSV.

Produces citation_info.csv with columns:
    citing_author, affiliation, affiliation_clean, latitude, longitude
"""

import json, csv, re
from config import CACHE_DIR

AFFILIATIONS_FILE  = f"{CACHE_DIR}/affiliations_done.json"
GEOCODE_CACHE_FILE = f"{CACHE_DIR}/geocode_cache.json"
OUTPUT_CSV         = "citation_info.csv"

CHINESE_MAPPING = {
    "中国科学技术大学":      "University of Science and Technology of China",
    "中国科学技术大学硕士生":  "University of Science and Technology of China",
    "上海交通大学":         "Shanghai Jiao Tong University",
    "西安电子科技大学":      "Xidian University",
    "长安大学":            "Chang'an University",
}

def clean_affiliation(affil):
    if affil in CHINESE_MAPPING:
        return CHINESE_MAPPING[affil]
    if " at " in affil.lower():
        affil = re.sub(r"^.*?\bat\b\s+", "", affil, flags=re.IGNORECASE)
    affil = re.sub(
        r"^(PhD|Ph\.D|MS|MSc|Master|Postdoc|Postdoctoral|Undergrad|Student|Graduate|Doctor"
        r"|Professor|Assistant Professor|Associate Professor|Senior|Research\w*|Lecturer"
        r"|Director|Fellow|Scientist|Engineer|Analyst|Manager|Chair|Distinguished|Honorary"
        r"|Visiting|Adjunct|Clinical|Principal|Head|Chief)[^,]*,\s*",
        "", affil, flags=re.IGNORECASE,
    )
    for sep in ["|", "｜", "&", ";"]:
        if sep in affil:
            affil = affil.split(sep)[0].strip()
    return affil.strip().strip(",").strip()

def main():
    with open(AFFILIATIONS_FILE) as f:
        data = json.load(f)
    with open(GEOCODE_CACHE_FILE) as f:
        geocache = json.load(f)

    rows = []
    for v in data.values():
        if not v["name"] or v["affiliation"] == "FAILED":
            continue
        affil_orig  = v["affiliation"]
        affil_clean = clean_affiliation(affil_orig)
        coords      = geocache.get(affil_clean)
        lat = coords[0] if coords else ""
        lon = coords[1] if coords else ""
        rows.append({
            "citing_author":     v["name"],
            "affiliation":       affil_orig,
            "affiliation_clean": affil_clean,
            "latitude":          lat,
            "longitude":         lon,
        })

    rows.sort(key=lambda r: r["citing_author"])

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "citing_author", "affiliation", "affiliation_clean", "latitude", "longitude"
        ])
        writer.writeheader()
        writer.writerows(rows)

    geocoded = sum(1 for r in rows if r["latitude"] != "")
    print(f"Exported {len(rows)} rows to {OUTPUT_CSV}")
    print(f"Geocoded: {geocoded} | No coordinates: {len(rows) - geocoded}")

if __name__ == "__main__":
    main()
