def agent_negotiation(worker, employer_offer, max_rounds=5):

    worker_ask = worker["expected_wage"]

    print(f"\n🔄 Negotiation Start (Worker {worker['worker_id']})")

    for round_num in range(1, max_rounds + 1):

        print(f"\nRound {round_num}")
        print(f"Worker asks: ₹{round(worker_ask,2)}")
        print(f"Employer offers: ₹{round(employer_offer,2)}")

        # Check agreement
        if abs(worker_ask - employer_offer) <= 10:
            final = (worker_ask + employer_offer) / 2
            print(f"✅ Agreement reached: ₹{round(final,2)}")
            return final

        # Employer increases offer
        if employer_offer < worker_ask:
            employer_offer += (worker_ask - employer_offer) * 0.4

        # Worker decreases expectation
        else:
            worker_ask -= (worker_ask - employer_offer) * 0.3

    final = (worker_ask + employer_offer) / 2
    print(f"⚖️ Final compromise: ₹{round(final,2)}")
    return final