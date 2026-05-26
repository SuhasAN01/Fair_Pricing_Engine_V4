from app.core.config import get_settings
from app.ml import phase5_urban as nlp

SERVICE_SKILL = nlp.SERVICE_SKILL
URBAN_MIN_WAGE = nlp.URBAN_MIN_WAGE


class NLPAnalysisService:
    def analyze_job(
        self,
        title: str,
        description: str,
        payment_unit: str,
        offered_wage_min: float,
        offered_wage_max: float,
        urgency: str = "REG",
    ) -> dict:
        params = nlp.extract_params_from_text(title, description, urgency)
        spike, market_mult, market_label = nlp.detect_market_signals(title, description)

        fair_wage, total_mult, labels, welfare_rate = nlp.compute_fair_wage(
            offered_wage_min, params, market_mult
        )
        if spike and market_label:
            labels = [market_label] + labels

        was_clamped = False
        if fair_wage < URBAN_MIN_WAGE:
            fair_wage = URBAN_MIN_WAGE
            was_clamped = True
            labels.append(f"clamped to Karnataka minimum ₹{URBAN_MIN_WAGE}")

        if offered_wage_max > 0:
            gap_pct = round((fair_wage - offered_wage_max) / offered_wage_max * 100, 1)
            verdict = (
                "underpaying" if gap_pct > 5
                else "overpaying" if gap_pct < -5
                else "aligned"
            )
        else:
            verdict = "unknown"

        service_code = params.get("U1_service", "GEN")
        explanation = nlp.explain_wage_urban(
            fair_wage, offered_wage_min, labels, payment_unit, service_code
        )
        skill_tier = SERVICE_SKILL.get(service_code, "Semi-Skilled")

        return {
            "computed_fair_wage": fair_wage,
            "total_multiplier": total_mult,
            "inferred_skill_tier": skill_tier,
            "wage_explanation": explanation,
            "offered_vs_fair": verdict,
            "was_clamped": was_clamped,
            "extracted_params": {k: params.get(k) for k in nlp.PARAM_COLS},
            "market_signal_detected": spike,
            "welfare_fund_rate": welfare_rate,
        }


nlp_analysis_service = NLPAnalysisService()
