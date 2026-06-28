"""
Optional: Manually fix failed geocoding entries.

After running step3_geocode.py, some institutions may still fail due to
unusual name formats. This script maps known problematic names to
searchable alternatives, and hardcodes coordinates for a few edge cases.

Run after step3_geocode.py, then re-run step4_generate_map.py.
"""

import json, time
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
from config import CACHE_DIR

GEOCODE_CACHE_FILE = f"{CACHE_DIR}/geocode_cache.json"

# Map problematic names to searchable alternatives
MANUAL_MAPPING = {
    "phd student of King's College London":                         "King's College London",
    "MaiNLP lab @ LMU Munich":                                      "Ludwig Maximilian University of Munich",
    "Division of Plastic and Reconstructive Surgery, Mayo Clinic":  "Mayo Clinic",
    "Assistant Professor of Plastic Surgery, Mayo Clinic":          "Mayo Clinic",
    "Special Project Associate II, Assistant Professor of Plastic Surgery, Mayo Clinic": "Mayo Clinic",
    "SJTU (26-), LMU Munich (20-26)":                              "Ludwig Maximilian University of Munich",
    "Huawei Canada and Queen's University":                         "Queen's University",
    "School of Intelligent Systems Engineering, Sun Yat-sen University": "Sun Yat-sen University",
    "School of Electronics and Information Technology, Sun Yat-sen University": "Sun Yat-sen University",
    "Institute of Computational Linguistics, Peking University":    "Peking University",
    "Salesforce AI Research":                                       "Salesforce",
    "VSB-Technical University of Ostrava":                          "VŠB-Technical University of Ostrava",
    "Technical University of Ostrava":                              "VŠB-Technical University of Ostrava",
    "Cincinnati Children's Hospital Medical Center / University of Cincinnati": "University of Cincinnati",
    "School of MIS, Kookmin University":                            "Kookmin University",
    "The University of Cassino and Southern Lazio":                 "University of Cassino",
    "Qwen Team, Alibaba Group":                                     "Alibaba Group",
    "IEEE senior member, Professor, Hefei University of Technology": "Hefei University of Technology",
    "IEEE Fellow, Professor, Shanghai Jiao Tong University":        "Shanghai Jiao Tong University",
    "The University of Texas MD Anderson Cancer Center":            "University of Texas MD Anderson Cancer Center",
    "Qiushi Distinguished Professor, Zhejiang University":          "Zhejiang University",
    "Microsoft Research Aisa":                                      "Microsoft",
    "Microsoft Research Asia":                                      "Microsoft",
    "Nanyang Technology University":                                "Nanyang Technological University",
    "Shanghai Innovation Institute (Email: xinyi@smail.nju.edu.cn)": "Nanjing University",
    "Microsoft CoreAI, Github Copilot":                             "Microsoft",
    "University of Modena and Reggio Emilia":                       "Università di Modena e Reggio Emilia",
    "WeChat - Basic Architecture Dept., Tencent Inc.":              "Tencent",
    "German Research Centre for Artificial Intelligence (DFKI))":   "DFKI Kaiserslautern",
    "HKUST VisLab":                                                 "Hong Kong University of Science and Technology",
    "Google Student Researcher":                                    "Google",
    "Foundation University of Health Sciences, Islamabad":          "Foundation University Islamabad",
    "PhD student University of Mannheim":                           "University of Mannheim",
    "School of Data Science and Engineering, East China Normal University": "East China Normal University",
    "UC San Diego (Cognitive Science)":                             "University of California San Diego",
    "Computer Network Information Center, CAS":                     "Chinese Academy of Sciences",
    "Computer Network Information Center, Chinese Academy of Sciences": "Chinese Academy of Sciences",
    "Computer Network Information Center, University of Chinese Academy of Sciences": "Chinese Academy of Sciences",
    "Institute of Automation Chinese Academy of Sciences":          "Chinese Academy of Sciences",
    "Institute of Information Engineering，Chinese Academy of Sciences": "Chinese Academy of Sciences",
    "ICB - Laboratoire Interdisciplinaire Carnot Bourgogne, Université de Bourgogne": "Université de Bourgogne",
    "State Key Laboratory of Water Resources and Hydropower Engineering Science,Wuhan": "Wuhan University",
    "University of Exeter Business School":                         "University of Exeter",
    "Lecturer (Asst. Prof.) @Macquarie University":                 "Macquarie University",
    "HUST PhD":                                                     "Huazhong University of Science and Technology",
    "Qwen Alibaba":                                                 "Alibaba Group",
    "MBZUAI":                                                       "Mohamed bin Zayed University of Artificial Intelligence",
    "MBZUAI Institute of Foundation Models, Silicon Valley Lab":    "Mohamed bin Zayed University of Artificial Intelligence",
    "Centre for Software Excellence, Huawei":                       "Huawei",
    "Università di Napoli Federico II, Napoli, Italy":              "Università degli Studi di Napoli Federico II",
    "Yonsei Unviersity":                                            "Yonsei University",
    "Dept. of Artificial Intelligence, China University of Petroleum": "China University of Petroleum",
    "China University of Petroleum (East China)":                   "China University of Petroleum",
    "Huawei << SUSTech":                                            "Southern University of Science and Technology",
    "Shanghai Jiaotong University / Shanghai AILab":                "Shanghai Jiao Tong University",
    "Allen Institute for AI (AI2)":                                 "Allen Institute for Artificial Intelligence",
    "Discipline of Business Analytics in Business School, The University of Sydney": "University of Sydney",
    "BI Norwegian Business School":                                 "BI Norwegian Business School Oslo",
    "Laboratory of Biophysics and Medical Technologies LR13ES07 (BTM) University of Tunis ELmanar, Higher": "University of Tunis El Manar",
    "High Institute of Sport and Physical Education of Ksar Said, University of Manouba, Manouba, Tunisia": "University of Manouba",
    "Ho Chi Minh City University of Technology and Engineering (HCM-UTE)": "Ho Chi Minh City University of Technology",
    "RPTU University Kaiserslautern-Landau":                        "Technische Universität Kaiserslautern",
    "Healthcare and AI Researcher, IRCCS \"S. De Bellis\"":         "IRCCS De Bellis",
    "Xiaohongshu Inc., University of Science and Technology of China": "University of Science and Technology of China",
    "Department of Computer Engineering Boğaziçi University":       "Boğaziçi University",
    "the German Research Center for AI (DFKI Berlin)":              "DFKI Berlin",
    "East China Normal University，School of Computer Science and Technology": "East China Normal University",
    "University of Science and Technology Beijing (USTB)":          "University of Science and Technology Beijing",
    "Professor of Xidian  University":                              "Xidian University",
    "Associate Professor @Hunan University Of Technology and Business": "Hunan University of Technology and Business",
    "Assistant Teaching Professor, University of California, San Diego": "University of California San Diego",
    "CLiPS (University of Antwerp)":                                "University of Antwerp",
    "Max Planck Institute for Security and Privacy (MPI-SP)":       "Max Planck Institute",
    "Salim Habib Univeristy":                                       "Salim Habib University",
    "CMU-Africa and Department of ECE, CMU":                        "Carnegie Mellon University",
    "University of Burgundy, France":                               "Université de Bourgogne",
    "Director of Tencent Jarvis Lab":                               "Tencent",
    "Ant Research":                                                 "Ant Group",
    "IAI-USTC":                                                     "University of Science and Technology of China",
}

# Direct coordinate assignment for entities without a geocodable address
MANUAL_COORDS = {
    "Thinking Machines Lab":                    [14.5995, 120.9842],   # Manila
    "Assistant Professor @ Zhongguancun Academy": [39.9042, 116.4074], # Beijing
    "DPMM, AIT":                                [13.7563, 100.5018],   # Bangkok
    "Biomap Research":                          [37.3861, -122.0839],  # Silicon Valley
    "VSB-Technical University of Ostrava":      [49.8209, 18.1625],
    "Technical University of Ostrava":          [49.8209, 18.1625],
    "BI Norwegian Business School":             [59.9139, 10.7522],
    "Atatürk Üniversitesi Spor Bilimleri Fakültesi, Beden Eğitimi ve Spor Bölümü": [39.9208, 41.2769],
    "Foundation University of Health Sciences, Islamabad": [33.6844, 73.0479],
    "Regenstrief Institue":                     [39.7684, -86.1581],
    "University of Texas Medical Branch":       [29.3099, -94.7977],
    "Microsoft Research Aisa":                  [39.9042, 116.4074],
    "Center for Biomedical Technology UPM":     [40.4168, -3.7038],
    "Meta Reality Labs":                        [37.4845, -122.1477],
    # No valid location — skip
    "Individual Research":      None,
    "Senior Applied Science Manager": None,
    "Data Scientist":           None,
    "Applied Data Science":     None,
    "Sr. Staff Software Engineer": None,
    "Sofware Engineer":         None,
    "Unknown affiliation":      None,
    "IEEE Senior Member":       None,
    "Associate  Professor in Computer Application": None,
    "Head of Solutions Architecture @ Nebius AI": None,
    "Chief AI Scientist in SUNMMIO Technology Ltd.": None,
    "School of Civil and Enviro. Engg": None,
    "Independent AI Researcher": None,
    "Associate Professor":      None,
}


def main():
    with open(GEOCODE_CACHE_FILE) as f:
        cache = json.load(f)

    geolocator = Nominatim(user_agent="citation_fix")
    fixed = 0

    # Apply direct coordinates first
    for name, coords in MANUAL_COORDS.items():
        if name in cache and cache[name] is None:
            cache[name] = coords
            if coords:
                print(f"[coords] {name}")
                fixed += 1

    # Apply name mappings
    for orig, standard in MANUAL_MAPPING.items():
        if orig not in cache or cache[orig] is not None:
            continue
        if standard in cache and cache[standard] is not None:
            cache[orig] = cache[standard]
            print(f"[cache]  {orig} → {standard}")
            fixed += 1
        else:
            try:
                loc = geolocator.geocode(standard, timeout=10)
                if loc:
                    cache[orig]     = [loc.latitude, loc.longitude]
                    cache[standard] = [loc.latitude, loc.longitude]
                    print(f"[geocode] {orig} → {standard}")
                    fixed += 1
                else:
                    print(f"[fail]   {standard}")
            except GeocoderTimedOut:
                print(f"[timeout] {standard}")
            time.sleep(1.2)

    with open(GEOCODE_CACHE_FILE, "w") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

    total_found = sum(1 for v in cache.values() if v is not None)
    print(f"\nFixed {fixed} entries. Cache now has {total_found} valid coordinates.")


if __name__ == "__main__":
    main()
