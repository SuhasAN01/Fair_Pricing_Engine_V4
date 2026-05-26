from app.schemas.ml import NegotiationRequest, NegotiationResponse, NegotiationRound


class NegotiationService:
    def simulate(self, req: NegotiationRequest) -> NegotiationResponse:
        worker_ask = req.worker_expected_wage
        employer_offer = req.employer_offer
        rounds_log: list[NegotiationRound] = []
        status = "compromise"

        for round_num in range(1, req.max_rounds + 1):
            rounds_log.append(NegotiationRound(
                round=round_num,
                worker_ask=round(worker_ask, 2),
                employer_offer=round(employer_offer, 2),
            ))
            if abs(worker_ask - employer_offer) <= 10:
                final = (worker_ask + employer_offer) / 2
                status = "agreed"
                return NegotiationResponse(
                    final_wage=round(final, 2),
                    rounds=rounds_log,
                    status=status,
                )
            if employer_offer < worker_ask:
                employer_offer += (worker_ask - employer_offer) * 0.4
            else:
                worker_ask -= (worker_ask - employer_offer) * 0.3

        final = (worker_ask + employer_offer) / 2
        return NegotiationResponse(
            final_wage=round(final, 2),
            rounds=rounds_log,
            status=status,
        )


negotiation_service = NegotiationService()
