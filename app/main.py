from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.core.security import require_api_key
from app.models import AnalyzeStartupRequest, AnalyzeStartupResponse, DeckUploadResponse, MemoResponse
from app.services.pipeline import DiligencePipeline
from app.storage.sqlite_store import SQLiteStore

settings = get_settings()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger("founder_diligence")

store = SQLiteStore(settings.database_path)
pipeline = DiligencePipeline(store=store)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    store.initialize()
    yield


app = FastAPI(
    title=settings.app_name,
    description="AI-powered first-pass startup diligence backend for angel investors and microfunds.",
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key", "X-Request-ID"],
)


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid4()))
    start = perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("Unhandled request error", extra={"request_id": request_id})
        response = JSONResponse(status_code=500, content={"detail": "Internal server error."})

    elapsed_ms = round((perf_counter() - start) * 1000, 2)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "%s %s %s %.2fms",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
        extra={"request_id": request_id},
    )
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready")
def ready() -> dict[str, object]:
    return {
        "status": "ready" if store.ping() else "not_ready",
        "environment": settings.app_env,
        "api_auth_enabled": settings.api_auth_enabled,
        "require_openai": settings.require_openai,
    }


@app.post("/upload-deck", response_model=DeckUploadResponse, dependencies=[Depends(require_api_key)])
async def upload_deck(file: UploadFile = File(...)) -> DeckUploadResponse:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Uploaded file must have a filename.")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF pitch decks are supported.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded PDF is empty.")
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail=f"PDF exceeds {settings.max_upload_mb} MB upload limit.")

    try:
        return pipeline.upload_deck(filename=file.filename, content=content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to process uploaded deck.") from exc


@app.post("/analyze-startup", response_model=AnalyzeStartupResponse, dependencies=[Depends(require_api_key)])
def analyze_startup(request: AnalyzeStartupRequest) -> AnalyzeStartupResponse:
    try:
        return pipeline.analyze_startup(request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to analyze startup.") from exc


@app.get("/memo/{memo_id}", response_model=MemoResponse, dependencies=[Depends(require_api_key)])
def get_memo(memo_id: str) -> MemoResponse:
    memo = store.get_memo(memo_id)
    if memo is None:
        raise HTTPException(status_code=404, detail="Memo not found.")
    return memo
