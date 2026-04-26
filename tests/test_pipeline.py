from app.models import AnalyzeStartupRequest
from app.services.pipeline import DiligencePipeline
from app.storage.sqlite_store import SQLiteStore


def test_analyze_startup_without_openai(tmp_path):
    store = SQLiteStore(str(tmp_path / "test.db"))
    pipeline = DiligencePipeline(store=store)

    response = pipeline.analyze_startup(
        AnalyzeStartupRequest(
            company_name="Acme AI",
            founder_bio="Founder built and led workflow products before.",
            website_text="AI platform for investor diligence workflows.",
            market_notes="Large and growing market with billion dollar TAM.",
            traction_notes="Three pilots and early revenue.",
        )
    )

    assert response.company_name == "Acme AI"
    assert response.memo.final_recommendation in {"Pass", "Maybe", "Strong Look"}
    assert store.get_memo(response.memo_id) is not None
