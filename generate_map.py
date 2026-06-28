"""
Step 4: Generate the citation impact map.

Reads affiliations_done.json and geocode_cache.json,
produces citation_map.html with colorful markers.
"""

import json, re, random
import folium
from collections import Counter
from config import CACHE_DIR, OUTPUT_HTML, TOTAL_INSTITUTIONS

AFFILIATIONS_FILE  = f"{CACHE_DIR}/affiliations_done.json"
GEOCODE_CACHE_FILE = f"{CACHE_DIR}/geocode_cache.json"

MARKER_COLORS = [
    "red", "blue", "green", "purple", "orange", "darkred", "lightred",
    "beige", "darkblue", "darkgreen", "cadetblue", "darkpurple",
    "pink", "lightblue", "lightgreen", "gray", "black", "lightgray",
]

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
        raw = json.load(f)
    with open(GEOCODE_CACHE_FILE) as f:
        geocache = json.load(f)

    # Build author list with cleaned affiliation
    affiliations = []
    for v in raw.values():
        if v["affiliation"] and v["affiliation"] != "FAILED":
            affiliations.append({
                "name":   v["name"],
                "clean":  clean_affiliation(v["affiliation"]),
            })

    total_authors = len(affiliations)

    # Group by cleaned affiliation
    groups = {}
    for a in affiliations:
        c = a["clean"]
        if c not in groups:
            groups[c] = []
        groups[c].append(a["name"])

    # Build map
    m = folium.Map(
        location=[20, 10],
        zoom_start=2,
        tiles="https://tile.openstreetmap.org/{z}/{x}/{y}.png",
        attr="© OpenStreetMap contributors",
    )

    color_list = list(MARKER_COLORS)
    random.seed(42)
    random.shuffle(color_list)

    placed = 0
    for idx, (clean, names) in enumerate(groups.items()):
        coords = geocache.get(clean)
        if not coords:
            continue
        lat, lon = coords
        count = len(names)
        color = color_list[idx % len(color_list)]

        author_list = "<br>".join(names[:10])
        if count > 10:
            author_list += f"<br>... and {count - 10} more"
        popup_html = f"<b>{clean}</b><br>{count} citing author(s)<br><br>{author_list}"

        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_html, max_width=300),
            tooltip=f"{clean} ({count} authors)",
            icon=folium.Icon(color=color, icon="info-sign"),
        ).add_to(m)
        placed += 1

    # Title banner
    title_html = f"""
    <div style="
        position: fixed; top: 20px; left: 50%; transform: translateX(-50%);
        background: white; border: 1px solid #ddd; border-radius: 10px;
        padding: 12px 24px; font-family: Arial, sans-serif;
        box-shadow: 2px 2px 12px rgba(0,0,0,0.15);
        z-index: 9999; text-align: center; white-space: nowrap;
    ">
        <div style="font-weight: bold; font-size: 16px; color: #222;">
            Global Citation Impact Map
        </div>
        <div style="font-size: 12px; color: #666; margin-top: 4px;">
            {total_authors} citing authors from {TOTAL_INSTITUTIONS} institutions worldwide
        </div>
    </div>"""
    m.get_root().html.add_child(folium.Element(title_html))

    m.save(OUTPUT_HTML)
    print(f"Map saved to {OUTPUT_HTML} ({placed} institutions plotted)")


if __name__ == "__main__":
    main()
