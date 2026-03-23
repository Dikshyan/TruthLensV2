from pydantic import BaseModel # type: ignore


# ── INCOMING REQUEST ──────────────────────────────────────────────────────────
class CheckRequest(BaseModel):
    text: str
    url: str = None  # optional: the page URL for extra context


# ── IBM NLU RESULT ────────────────────────────────────────────────────────────
class IBMResult(BaseModel):
    keywords: list[str]
    entities: list[str]
    sentiment: str       # "positive" | "negative" | "neutral"
    categories: list[str]


# ── GOOGLE SEARCH RESULT ──────────────────────────────────────────────────────
class SearchResult(BaseModel):
    title: str
    link: str
    snippet: str


# ── INDIVIDUAL CLAIM ──────────────────────────────────────────────────────────
class Claim(BaseModel):
    claim: str           # the specific claim extracted from the text
    verdict: str         # "Supported" | "Contradicted" | "Unverified"
    reasoning: str       # why this verdict


# ── GEMINI ANALYSIS RESULT ────────────────────────────────────────────────────
class GeminiResult(BaseModel):
    score: int               # 0–100 credibility score
    verdict: str             # "Trustworthy" | "Suspicious" | "Misinformation"
    explanation: str         # overall explanation
    claims: list[Claim]      # breakdown of individual claims
    suggestions: list[str]   # things user can do to verify further


# ── FINAL API RESPONSE ────────────────────────────────────────────────────────
class CheckResponse(BaseModel):
    score: int
    verdict: str
    explanation: str
    keywords: list[str]
    entities: list[str]
    sentiment: str
    sources: list[SearchResult]
    claims: list[Claim]
    suggestions: list[str]