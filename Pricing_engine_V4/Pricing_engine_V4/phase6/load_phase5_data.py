import pandas as pd


def load_jobs(path="jobs_phase5_enriched.csv"):

    print("📂 Loading Phase 5 data...")

    df = pd.read_csv(path)

    print(f"✅ Loaded {len(df)} rows\n")

    jobs = []

    for idx, row in df.iterrows():

        job = {
            "job_id": idx,
            "title": row.get("title", "Unknown Job"),
            "fair_wage": row.get("computed_fair_wage", 500),
            "skill_required": map_skill(row.get("inferred_skill_tier", "Semi-Skilled"))
        }

        jobs.append(job)

    return jobs


def map_skill(skill_text):

    mapping = {
        "Entry": 1,
        "Semi-Skilled": 2,
        "Skilled": 3,
        "Highly Skilled": 4
    }

    return mapping.get(skill_text, 2)