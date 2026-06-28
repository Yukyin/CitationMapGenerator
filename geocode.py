"""
Step 3: Clean institution names and geocode them via Nominatim.

Cleans role prefixes ("PhD Student at ...", "Professor, ...") before geocoding.
Results cached in geocode_cache.json — re-running only processes new entries.
"""

import json, os, time, re
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
from config import CACHE_DIR

AFFILIATIONS_FILE  = f"{CACHE_DIR}/affiliations_done.json"
GEOCODE_CACHE_FILE = f"{CACHE_DIR}/geocode_cache.json"

# Known Chinese institution names → English
CHINESE_MAPPING = {
    "中国科学技术大学":     "University of Science and Technology of China",
    "中国科学技术大学硕士生": "University of Science and Technology of China",
    "上海交通大学":        "Shanghai Jiao Tong University",
    "西安电子科技大学":     "Xidian University",
    "长安大学":           "Chang'an University",
}


def clean_affiliation(affil):
    if affil in CHINESE_MAPPING:
        return CHINESE_MAPPING[affil]
    # Handle "Role at Institution" pattern
    if " at " in affil.lower():
        affil = re.sub(r"^.*?\bat\b\s+", "", affil, flags=re.IGNORECASE)
    # Handle "Role, Institution" pattern
    affil = re.sub(
        r"^(PhD|Ph\.D|MS|MSc|Master|Postdoc|Postdoctoral|Undergrad|Student|Graduate|Doctor"
        r"|Professor|Assistant Professor|Associate Professor|Senior|Research\w*|Lecturer"
        r"|Director|Fellow|Scientist|Engineer|Analyst|Manager|Chair|Distinguished|Honorary"
        r"|Visiting|Adjunct|Clinical|Principal|Head|Chief)[^,]*,\s*",
        "", affil, flags=re.IGNORECASE,
    )
    # Take first segment before | & ;
    for sep in ["|", "｜", "&", ";"]:
        if sep in affil:
            affil = affil.split(sep)[0].strip()
    return affil.strip().strip(",").strip()


def load_geocode_cache():
    if os.path.exists(GEOCODE_CACHE_FILE):
        with open(GEOCODE_CACHE_FILE) as f:
            return json.load(f)
    return {}


def save_geocode_cache(cache):
    with open(GEOCODE_CACHE_FILE, "w") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)


def main():
    with open(AFFILIATIONS_FILE) as f:
        data = json.load(f)

    # Collect unique cleaned names
    unique = {}
    for v in data.values():
        if v["affiliation"] and v["affiliation"] != "FAILED":
            cleaned = clean_affiliation(v["affiliation"])
            if cleaned and len(cleaned) > 2:
                unique[cleaned] = True

    cache = load_geocode_cache()
    to_geocode = [k for k in unique if k not in cache]
    print(f"{len(unique)} unique institutions | {len(to_geocode)} need geocoding")

    geolocator = Nominatim(user_agent="citation_map_opensource")

    for i, affil in enumerate(to_geocode):
        try:
            loc = geolocator.geocode(affil, timeout=10)
            if loc:
                cache[affil] = [loc.latitude, loc.longitude]
                print(f"[{i+1}/{len(to_geocode)}] OK: {affil}")
            else:
                short = affil.split(",")[0].strip()
                loc = geolocator.geocode(short, timeout=10) if short != affil else None
                if loc:
                    cache[affil] = [loc.latitude, loc.longitude]
                    print(f"[{i+1}/{len(to_geocode)}] OK (short): {affil}")
                else:
                    cache[affil] = None
                    print(f"[{i+1}/{len(to_geocode)}] NOT FOUND: {affil}")
        except (GeocoderTimedOut, GeocoderServiceError):
            cache[affil] = None
            print(f"[{i+1}/{len(to_geocode)}] TIMEOUT: {affil}")

        time.sleep(1.2)
        if i % 20 == 0:
            save_geocode_cache(cache)

    save_geocode_cache(cache)
    found = sum(1 for v in cache.values() if v is not None)
    print(f"\nDone! {found}/{len(cache)} institutions geocoded")
    print(f"Cache saved to {GEOCODE_CACHE_FILE}")


if __name__ == "__main__":
    main()
