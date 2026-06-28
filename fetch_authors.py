"""
Step 1: Fetch all citing authors from Google Scholar.

Uses the citation_map package. Must be run locally (not on a datacenter IP).
Result saved to cache/<SCHOLAR_ID>/all_citing_author_paper_tuple_list.pkl
"""

from citation_map import generate_citation_map
from config import SCHOLAR_ID

if __name__ == "__main__":
    # Runs the full pipeline but we only need the first stage (citing authors).
    # The package caches results automatically — subsequent runs load from cache.
    generate_citation_map(SCHOLAR_ID)
