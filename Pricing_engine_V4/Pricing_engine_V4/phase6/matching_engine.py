import pandas as pd
import random

# Function to match workers to a job based on skill, wage, and distance
def match_workers_to_job(workers_df, job):
    workers_df["score"] = (
        (4 - abs(workers_df["skill_tier"] - job["skill_required"])) * 2
        - workers_df["distance_km"] * 0.5
        - abs(workers_df["expected_wage"] - job["fair_wage"]) * 0.01
    )
    return workers_df.sort_values(by="score", ascending=False)

# Simple wage negotiation function
def negotiate_wage(worker, employer_offer, max_rounds=10, tolerance=20):
    worker_ask = worker["expected_wage"]
    for _ in range(max_rounds):
        if abs(worker_ask - employer_offer) <= tolerance:
            return (worker_ask + employer_offer) / 2
        if employer_offer < worker_ask:
            employer_offer += (worker_ask - employer_offer) * 0.3
        elif employer_offer > worker_ask:
            worker_ask += (employer_offer - worker_ask) * 0.3
    return (worker_ask + employer_offer) / 2

# Example worker generation (replace with real data when ready)
def generate_workers_for_job(job, num_workers=50):
    workers = []
    base_skill = job["skill_required"]
    fair_wage = job["fair_wage"]
    
    for i in range(num_workers):
        skill = max(1, min(4, base_skill + random.choice([-1, 0, 1])))
        experience = round(random.uniform(1, 15), 1)
        rating = round(random.uniform(3.0, 5.0), 2)
        distance = round(random.uniform(1, 30), 1)
        
        skill_bias = 0.9 if skill < base_skill else 1.1 if skill > base_skill else 1.0
        noise = random.uniform(0.95, 1.05)
        expected_wage = round(fair_wage * skill_bias * noise, 2)
        
        workers.append({
            "worker_id": f"{job['job_id']}_{i}",
            "job_id": job["job_id"],
            "skill_tier": skill,
            "experience_years": experience,
            "rating": rating,
            "distance_km": distance,
            "expected_wage": expected_wage
        })
    return pd.DataFrame(workers)

# Example usage with mock job data
def run_phase6():
    jobs = [
        {"job_id": 1, "title": "Electrician Repair", "fair_wage": 1000, "skill_required": 3},
        {"job_id": 2, "title": "Plumbing Work", "fair_wage": 800, "skill_required": 2}
    ]
    
    for job in jobs:
        workers_df = generate_workers_for_job(job)
        matched = match_workers_to_job(workers_df, job)
        print(f"\nTop matches for job '{job['title']}':")
        for _, worker in matched.head(5).iterrows():
            final_wage = negotiate_wage(worker, employer_offer=job["fair_wage"])
            print(f"Worker {worker['worker_id']} final negotiated wage: {final_wage:.2f}")

if __name__ == "__main__":
    run_phase6()