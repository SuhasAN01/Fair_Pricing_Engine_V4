from load_phase5_data import load_jobs
from worker_generator import generate_workers_for_job
from matching_engine import match_workers_to_job
from agent_negotiation import agent_negotiation


def run_phase6():

    print("\n🚀 Running Phase 6...\n")

    # Load Phase 5 data
    jobs = load_jobs("../outputs/jobs_phase5_enriched.csv")

    print(f"Total Jobs Loaded: {len(jobs)}\n")

    if len(jobs) == 0:
        print("❌ No jobs found. Check CSV path.")
        return

    # Loop through first 3 jobs (reduce output size)
    for job in jobs[:3]:

        print("\n==============================")
        print(f"Job: {job['title']}")
        print(f"Fair Wage: ₹{job['fair_wage']}")
        print("==============================")

        # Generate workers
        workers_df = generate_workers_for_job(job)

        # Match workers
        matched = match_workers_to_job(workers_df, job)

        # Take top 3 workers
        for _, worker in matched.head(3).iterrows():

            print("\n------------------------------")
            print(f"Worker ID: {worker['worker_id']}")
            print(f"Skill Tier: {worker['skill_tier']}")
            print(f"Expected Wage: ₹{worker['expected_wage']}")
            print(f"Distance: {worker['distance_km']} km")
            print(f"Rating: {worker['rating']}")

            # Agent-based negotiation
            final_wage = agent_negotiation(worker, job["fair_wage"])

            print(f"\n🎯 Final Negotiated Wage: ₹{round(final_wage, 2)}")
            print("------------------------------")


# Run function
if __name__ == "__main__":
    run_phase6()