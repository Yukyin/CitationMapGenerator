"""
Step 2: Fetch institution affiliations for all citing authors via ScraperAPI.

Resume-safe: skips already-fetched authors. If you run out of API credits,
update SCRAPER_API_KEY in config.py and re-run — it continues from where it left off.
"""

import pickle, json, os, time, random, requests
from bs4 import BeautifulSoup
from config import SCHOLAR_ID, SCRAPER_API_KEY, CACHE_DIR

AUTHORS_CACHE  = f"{CACHE_DIR}/all_citing_author_paper_tuple_list.pkl"
PROGRESS_FILE  = f"{CACHE_DIR}/affiliation_progress.json"
OUTPUT_FILE    = f"{CACHE_DIR}/affiliations_done.json"

SLEEP_MIN, SLEEP_MAX = 1, 3


def load_authors():
    with open(AUTHORS_CACHE, "rb") as f:
        data = pickle.load(f)
    print(f"Loaded {len(data)} citing author records")
    return data


def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {}


def save(progress, results):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)
    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


def fetch_affiliation(author_id):
    url = f"https://scholar.google.com/citations?user={author_id}&hl=en"
    api_url = (
        f"http://api.scraperapi.com"
        f"?api_key={SCRAPER_API_KEY}"
        f"&url={requests.utils.quote(url, safe='')}"
    )
    try:
        resp = requests.get(api_url, timeout=30)
        if resp.status_code != 200:
            return None, None
        soup = BeautifulSoup(resp.text, "html.parser")
        name_tag  = soup.find("div", id="gsc_prf_in")
        affil_tag = soup.find("div", class_="gsc_prf_il")
        name      = name_tag.text.strip()  if name_tag  else ""
        affil     = affil_tag.text.strip() if affil_tag else ""
        return (name, affil) if name else (None, None)
    except Exception as e:
        print(f"  (error: {e})", end=" ")
        return None, None


def main():
    os.makedirs(CACHE_DIR, exist_ok=True)
    data     = load_authors()
    progress = load_progress()

    # Collect unique author IDs
    author_ids = {}
    for entry in data:
        if isinstance(entry, (list, tuple)) and len(entry) >= 1:
            aid = entry[0]
            if isinstance(aid, str) and aid != "No_author_found":
                author_ids[aid] = True

    all_ids = list(author_ids.keys())
    total   = len(all_ids)
    done    = sum(1 for v in progress.values() if v["affiliation"] != "FAILED")
    print(f"Total: {total} unique authors | Done: {done} | Remaining: {total - len(progress)}")

    results = dict(progress)

    for i, aid in enumerate(all_ids):
        # Skip successfully fetched; retry failures
        if aid in progress and progress[aid]["affiliation"] != "FAILED":
            continue

        print(f"[{i+1}/{total}] {aid} ...", end=" ", flush=True)
        name, affil = fetch_affiliation(aid)

        if name is None:
            print("FAILED")
            results[aid] = {"name": "", "affiliation": "FAILED"}
        else:
            print(f"{name} | {affil}")
            results[aid] = {"name": name, "affiliation": affil}

        progress[aid] = results[aid]

        if (i + 1) % 20 == 0:
            save(progress, results)
            success = sum(1 for v in results.values() if v["affiliation"] != "FAILED")
            print(f"  --> Saved. Success so far: {success}/{total}")

        time.sleep(random.uniform(SLEEP_MIN, SLEEP_MAX))

    save(progress, results)
    success = sum(1 for v in results.values() if v["affiliation"] != "FAILED")
    print(f"\nDone! Success: {success} | Failed: {total - success}")
    print(f"Results saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
