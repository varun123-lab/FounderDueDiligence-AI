from typing import Any, Literal

from pydantic import BaseModel, Field


Recommendation = Literal["Pass", "Maybe", "Strong Look"]
ConfidenceLevel = Literal["Low", "Medium", "High"]


class DeckSection(BaseModel):
    title: str
    content: str


class DeckUploadResponse(BaseModel):
    deck_id: str
    filename: str
    page_count: int
    character_count: int
    sections: list[DeckSection]


class AnalyzeStartupRequest(BaseModel):
    company_name: str = Field(..., min_length=1)
    deck_id: str | None = None
    founder_bio: str | None = None
    website_text: str | None = None
    market_notes: str | None = None
    traction_notes: str | None = None
    require_openai: bool = False


class Scorecard(BaseModel):
    founder_score: int = Field(..., ge=1, le=10)
    market_score: int = Field(..., ge=1, le=10)
    product_score: int = Field(..., ge=1, le=10)
    traction_score: int = Field(..., ge=1, le=10)


class AnalystOutput(BaseModel):
    company_summary: str
    scores: Scorecard
    strengths: list[str]
    red_flags: list[str]
    score_rationale: list[str] = Field(default_factory=list)
    evidence: list[str] = Field(default_factory=list)
    confidence_level: ConfidenceLevel = "Low"


class SkepticOutput(BaseModel):
    major_risks: list[str]
    weak_assumptions: list[str]
    diligence_questions: list[str]
    missing_evidence: list[str]
    pass_reasons: list[str]
    evidence_gaps_by_category: dict[str, list[str]] = Field(default_factory=dict)


class InvestmentMemo(BaseModel):
    company_overview: str
    founder_assessment: str
    market_opportunity: str
    product_moat: str
    traction: str
    risks: list[str]
    diligence_questions: list[str]
    final_recommendation: Recommendation
    confidence_level: ConfidenceLevel = "Low"
    decision_rationale: list[str] = Field(default_factory=list)
    disclaimer: str = (
        "This is AI-assisted first-pass diligence, not investment, legal, tax, or financial advice. "
        "All outputs require independent verification."
    )


class InputQuality(BaseModel):
    overall_quality: ConfidenceLevel
    character_count: int
    missing_inputs: list[str]
    warnings: list[str]


class AnalyzeStartupResponse(BaseModel):
    memo_id: str
    company_name: str
    analyst: AnalystOutput
    skeptic: SkepticOutput
    memo: InvestmentMemo
    source_summary: dict[str, Any]


class MemoResponse(BaseModel):
    memo_id: str
    company_name: str
    memo: InvestmentMemo
    analyst: AnalystOutput
    skeptic: SkepticOutput
    source_summary: dict[str, Any]
