from app.models import AnalystOutput, InvestmentMemo, Scorecard, SkepticOutput
from app.services.llm_client import LLMClient


def build_context(
    *,
    company_name: str,
    deck_text: str | None,
    founder_bio: str | None,
    website_text: str | None,
    market_notes: str | None,
    traction_notes: str | None,
) -> str:
    parts = [
        f"Company: {company_name}",
        f"Founder bio:\n{founder_bio or 'Not provided'}",
        f"Website text:\n{website_text or 'Not provided'}",
        f"Market notes:\n{market_notes or 'Not provided'}",
        f"Traction notes:\n{traction_notes or 'Not provided'}",
        f"Pitch deck text:\n{deck_text or 'Not provided'}",
    ]
    return "\n\n".join(parts)[:36000]


def _fallback_error(last_error: str | None) -> RuntimeError:
    detail = f" Last OpenAI error: {last_error}" if last_error else ""
    return RuntimeError(f"OpenAI analysis failed and fallback mode is disabled.{detail}")


class DiligenceAnalystAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, context: str, *, allow_fallback: bool = True) -> AnalystOutput:
        result = self.llm.structured_completion(
            system_prompt=(
                "You are a rigorous startup diligence analyst for angel investors and microfunds. "
                "Use only the supplied materials. Do not invent customers, revenue, investors, market data, "
                "or founder history. Score conservatively: 1-3 weak or missing evidence, 4-6 plausible but "
                "unproven, 7-8 strong supplied evidence, 9-10 exceptional verified evidence. "
                "Separate facts from claims. Mention uncertainty clearly. Return strict JSON matching the schema."
            ),
            user_prompt=context,
            schema=AnalystOutput,
        )
        if isinstance(result, AnalystOutput):
            return result
        if not allow_fallback:
            raise _fallback_error(self.llm.last_error)
        return self._fallback(context)

    def _fallback(self, context: str) -> AnalystOutput:
        lower = context.lower()
        founder_score = 7 if any(word in lower for word in ["founded", "exit", "led", "built"]) else 5
        market_score = 7 if any(word in lower for word in ["billion", "tam", "large market", "growing"]) else 5
        product_score = 7 if any(word in lower for word in ["proprietary", "ai", "workflow", "platform"]) else 5
        traction_score = 7 if any(word in lower for word in ["revenue", "customers", "pilots", "growth"]) else 4

        red_flags = []
        if traction_score <= 4:
            red_flags.append("Traction evidence is limited or unclear.")
        if market_score <= 5:
            red_flags.append("Market size and urgency need stronger support.")

        return AnalystOutput(
            company_summary="First-pass analysis generated from the provided diligence materials.",
            scores=Scorecard(
                founder_score=founder_score,
                market_score=market_score,
                product_score=product_score,
                traction_score=traction_score,
            ),
            strengths=[
                "Clear enough materials to form an initial diligence view.",
                "Potential investor interest if the team can substantiate traction and market urgency.",
            ],
            red_flags=red_flags,
            score_rationale=[
                "Scores are heuristic fallback estimates because OpenAI analysis is not active.",
                "Use OPENAI_API_KEY for evidence-aware analysis on real startups.",
            ],
            evidence=[
                "Fallback mode only checks for broad keywords in the provided text.",
            ],
            confidence_level="Low",
        )


class SkepticalInvestorAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, context: str, *, allow_fallback: bool = True) -> SkepticOutput:
        result = self.llm.structured_completion(
            system_prompt=(
                "You are a skeptical early-stage investor. Challenge every material claim using only the "
                "supplied evidence. Focus on risks that would change an investment decision: founder-market fit, "
                "market urgency, competition, product defensibility, traction quality, GTM, pricing, retention, "
                "and financing risk. Ask concrete diligence questions that an investor can send to the founder. "
                "Return strict JSON matching the schema."
            ),
            user_prompt=context,
            schema=SkepticOutput,
        )
        if isinstance(result, SkepticOutput):
            return result
        if not allow_fallback:
            raise _fallback_error(self.llm.last_error)
        return self._fallback()

    def _fallback(self) -> SkepticOutput:
        return SkepticOutput(
            major_risks=[
                "Customer pain may not be urgent enough to support fast adoption.",
                "Competitive differentiation may be difficult to defend.",
                "Fundraising story may depend on claims that need external validation.",
            ],
            weak_assumptions=[
                "Market demand is assumed before enough customer proof is shown.",
                "Go-to-market efficiency is not yet proven.",
            ],
            diligence_questions=[
                "Who are the current customers or design partners, and what did they pay?",
                "What specific workflow or budget is being displaced?",
                "What evidence shows the founders can win this market?",
                "What retention, engagement, or pipeline metrics exist today?",
            ],
            missing_evidence=[
                "Customer references or signed pilots.",
                "Revenue quality and pipeline details.",
                "Competitive win/loss evidence.",
            ],
            pass_reasons=[
                "Pass if traction is mostly anecdotal.",
                "Pass if the product is a feature rather than a durable company.",
            ],
            evidence_gaps_by_category={
                "traction": ["Revenue, retention, pipeline, and customer reference evidence need validation."],
                "market": ["Market sizing and buyer urgency need independent support."],
                "product": ["Differentiation and defensibility need proof against direct competitors."],
            },
        )


class InvestmentMemoGenerator:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(
        self,
        context: str,
        analyst: AnalystOutput,
        skeptic: SkepticOutput,
        *,
        allow_fallback: bool = True,
    ) -> InvestmentMemo:
        prompt = (
            f"{context}\n\nAnalyst output:\n{analyst.model_dump_json()}\n\n"
            f"Skeptic output:\n{skeptic.model_dump_json()}"
        )
        result = self.llm.structured_completion(
            system_prompt=(
                "Generate a first-pass investment memo for an early-stage investor. Be balanced, skeptical, "
                "and evidence-aware. Use only the supplied materials plus the analyst and skeptic outputs. "
                "Do not present unverified claims as facts. Strong Look requires strong evidence across founder, "
                "market, product, and traction. Pass if evidence is thin or risks dominate. Return strict JSON "
                "matching the schema."
            ),
            user_prompt=prompt,
            schema=InvestmentMemo,
        )
        if isinstance(result, InvestmentMemo):
            return result
        if not allow_fallback:
            raise _fallback_error(self.llm.last_error)
        return self._fallback(analyst, skeptic)

    def _fallback(self, analyst: AnalystOutput, skeptic: SkepticOutput) -> InvestmentMemo:
        scores = analyst.scores
        average_score = (
            scores.founder_score + scores.market_score + scores.product_score + scores.traction_score
        ) / 4
        recommendation = "Strong Look" if average_score >= 7.5 else "Maybe" if average_score >= 5.5 else "Pass"

        return InvestmentMemo(
            company_overview=analyst.company_summary,
            founder_assessment=f"Founder score: {scores.founder_score}/10. Review founder-market fit and execution history.",
            market_opportunity=f"Market score: {scores.market_score}/10. Validate market size, urgency, and budget ownership.",
            product_moat=f"Product score: {scores.product_score}/10. Assess whether differentiation can compound over time.",
            traction=f"Traction score: {scores.traction_score}/10. Confirm revenue, pipeline, retention, and customer references.",
            risks=skeptic.major_risks + analyst.red_flags,
            diligence_questions=skeptic.diligence_questions,
            final_recommendation=recommendation,
            confidence_level=analyst.confidence_level,
            decision_rationale=[
                f"Average score is {average_score:.1f}/10.",
                "Fallback memo should be treated as a demo-quality result unless OpenAI analysis is enabled.",
            ],
        )
