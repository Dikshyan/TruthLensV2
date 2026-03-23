from fastapi import FastAPI, HTTPException # type: ignore
from fastapi.middleware.cors import CORSMiddleware # type: ignore
from dotenv import load_dotenv # type: ignore

from models import CheckRequest, CheckResponse
from services.ibm import extract_keywords
from services.search import search_evidence
from services.gemini import analyze_with_gemini

load_dotenv()

app = FastAPI(title="TruthLens v2 API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # lock this down before deploying
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── MAIN ROUTE ────────────────────────────────────────────────────────────────
@app.post("/api/check", response_model=CheckResponse)
async def check_content(request: CheckRequest):
    """
    Full pipeline:
    1. IBM NLU  → extract keywords, entities, sentiment
    2. Google   → search for evidence using those keywords
    3. Gemini   → analyze text against evidence, return verdict
    """

    # TODO: Wire the 3 steps together
    # ─────────────────────────────────────────────────────────────────────────
    try:
        # Step 1 — IBM NLU
        ibm_result = await extract_keywords(request.text)
    
        # Step 2 — Google Search
        sources = await search_evidence(ibm_result)
    
        # Step 3 — Gemini
        gemini_result = await analyze_with_gemini(request.text, sources)
    
        return CheckResponse(
            score=gemini_result.score,
            verdict=gemini_result.verdict,
            explanation=gemini_result.explanation,
            keywords=ibm_result.keywords,
            entities=ibm_result.entities,
            sentiment=ibm_result.sentiment,
            sources=sources,
            claims=gemini_result.claims,
            suggestions=gemini_result.suggestions
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    # ─────────────────────────────────────────────────────────────────────────

    pass


# ── HEALTH CHECK ──────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "version": "2.0.0"}