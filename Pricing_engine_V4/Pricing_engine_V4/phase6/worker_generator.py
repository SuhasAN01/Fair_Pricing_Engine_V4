import random
import pandas as pd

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