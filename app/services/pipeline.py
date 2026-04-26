from uuid import uuid4

from app.core.config import get_settings
from app.models import AnalyzeStartupRequest, AnalyzeStartupResponse, DeckUploadResponse, InputQuality, MemoResponse
from app.services.agents import DiligenceAnalystAgent, InvestmentMemoGenerator, SkepticalInvestorAgent, build_context
from app.services.llm_client import LLMClient
from app.services.pdf_extractor import PDFExtractor
from app.storage.sqlite_store import SQLiteStore


class DiligencePipeline:
    def __init__(self, store: SQLiteStore) -> None:
        self.settings = get_settings()
        self.store = store
        self.extractor = PDFExtractor()
        self.llm = LLMClient()
        self.analyst = DiligenceAnalystAgent(self.llm)
        self.skeptic = SkepticalInvestorAgent(self.llm)
        self.memo_generator = InvestmentMemoGenerator(self.llm)

    def upload_deck(self, *, filename: str, content: bytes) -> DeckUploadResponse:
        raw_text, page_count, sections = self.extractor.extract(content)
        deck_id = str(uuid4())
        response = DeckUploadResponse(
            deck_id=deck_id,
            filename=filename,
            page_count=page_count,
            character_count=len(raw_text),
            sections=sections,
        )
        self.store.save_deck(deck=response, raw_text=raw_text)
        return response

    def analyze_startup(self, request: AnalyzeStartupRequest) -> AnalyzeStartupResponse:
        deck_text = None
        deck_summary = None
        if request.deck_id:
            deck = self.store.get_deck(request.deck_id)
            if deck is None:
                raise KeyError("Deck not found.")
            deck_text = deck["raw_text"]
            deck_summary = {
                "deck_id": request.deck_id,
                "filename": deck["filename"],
                "page_count": deck["page_count"],
                "character_count": deck["character_count"],
            }

        input_quality = self._assess_input_quality(
            deck_text=deck_text,
            founder_bio=request.founder_bio,
            website_text=request.website_text,
            market_notes=request.market_notes,
            traction_notes=request.traction_notes,
        )

        if not any([deck_text, request.founder_bio, request.website_text, request.market_notes, request.traction_notes]):
            raise ValueError("Provide at least one diligence input or a valid deck_id.")

        require_openai = request.require_openai or self.settings.require_openai
        if require_openai and not self.llm.enabled:
            raise ValueError("OPENAI_API_KEY is required for real analysis. Add it to .env or unset REQUIRE_OPENAI.")

        context = build_context(
            company_name=request.company_name,
            deck_text=deck_text,
            founder_bio=request.founder_bio,
            website_text=request.website_text,
            market_notes=request.market_notes,
            traction_notes=request.traction_notes,
        )
        analyst = self.analyst.run(context, allow_fallback=not require_openai)
        skeptic = self.skeptic.run(context, allow_fallback=not require_openai)
        memo = self.memo_generator.run(context, analyst, skeptic, allow_fallback=not require_openai)
        memo.disclaimer = self.settings.investment_disclaimer

        memo_id = str(uuid4())
        source_summary = {
            "used_openai": self.llm.enabled,
            "analysis_mode": "openai" if self.llm.enabled else "fallback",
            "model": self.llm.model if self.llm.enabled else None,
            "disclaimer": self.settings.investment_disclaimer,
            "input_quality": input_quality.model_dump(),
            "deck": deck_summary,
            "founder_bio_provided": bool(request.founder_bio),
            "website_text_provided": bool(request.website_text),
            "market_notes_provided": bool(request.market_notes),
            "traction_notes_provided": bool(request.traction_notes),
        }
        response = AnalyzeStartupResponse(
            memo_id=memo_id,
            company_name=request.company_name,
            analyst=analyst,
            skeptic=skeptic,
            memo=memo,
            source_summary=source_summary,
        )
        self.store.save_memo(MemoResponse(**response.model_dump()))
        return response

    def _assess_input_quality(
        self,
        *,
        deck_text: str | None,
        founder_bio: str | None,
        website_text: str | None,
        market_notes: str | None,
        traction_notes: str | None,
    ) -> InputQuality:
        inputs = {
            "pitch deck": deck_text,
            "founder bio": founder_bio,
            "website/product text": website_text,
            "market notes": market_notes,
            "traction notes": traction_notes,
        }
        missing_inputs = [name for name, value in inputs.items() if not value or not value.strip()]
        character_count = sum(len(value or "") for value in inputs.values())
        warnings: list[str] = []

        if character_count < 1200:
            warnings.append("Input set is thin. Real diligence improves with a deck, founder bio, traction details, and market notes.")
        if not deck_text:
            warnings.append("No pitch deck text was included.")
        if not traction_notes:
            warnings.append("Traction notes are missing; revenue, pilots, retention, or pipeline will be hard to assess.")
        if not founder_bio:
            warnings.append("Founder bio is missing; founder-market fit score will be low-confidence.")

        if character_count >= 5000 and len(missing_inputs) <= 1:
            quality = "High"
        elif character_count >= 1500 and len(missing_inputs) <= 2:
            quality = "Medium"
        else:
            quality = "Low"

        return InputQuality(
            overall_quality=quality,
            character_count=character_count,
            missing_inputs=missing_inputs,
            warnings=warnings,
        )
