import httpx # type: ignore
import asyncio
import os
import json
from models import GeminiResult, Claim, SearchResult

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"

MAX_RETRIES = 4       # how many times to retry on 429
BASE_DELAY  = 15      # seconds to wait before first retry (doubles each attempt)


def build_prompt(text: str, sources: list[SearchResult]) -> str:
    evidence_text = ""
    for i, source in enumerate(sources, 1):
        evidence_text += f"\nSource {i}: {source.title}\n"
        evidence_text += f"URL: {source.link}\n"
        evidence_text += f"Summary: {source.snippet}\n"

    prompt = f"""
You are a professional fact-checker. Analyze the following text for misinformation.
You have been provided with real search results as evidence.

TEXT TO ANALYZE:
\"\"\"{text}\"\"\"

SEARCH EVIDENCE:
{evidence_text}

INSTRUCTIONS:
- Compare the text against the evidence
- Identify each individual claim in the text
- Determine if each claim is Supported, Contradicted, or Unverified by the evidence
- Give an overall credibility score from 0 to 100
- Classify the text as one of: Trustworthy (70-100), Suspicious (40-69), Misinformation (0-39)
- Suggest 3 specific ways the user can verify this content themselves

YOU MUST RESPOND ONLY WITH VALID JSON. NO other text, no markdown, no backticks.

{{
  "score": <integer 0-100>,
  "verdict": "<Trustworthy | Suspicious | Misinformation>",
  "explanation": "<2-3 sentence overall summary of your analysis>",
  "claims": [
    {{
      "claim": "<specific claim from the text>",
      "verdict": "<Supported | Contradicted | Unverified>",
      "reasoning": "<one sentence why>"
    }}
  ],
  "suggestions": [
    "<specific suggestion 1>",
    "<specific suggestion 2>",
    "<specific suggestion 3>"
  ]
}}
"""
    return prompt


async def analyze_with_gemini(text: str, sources: list[SearchResult]) -> GeminiResult:
    """
    Sends text + evidence to Gemini.
    Retries up to MAX_RETRIES times on 429 with exponential backoff.
    """
    prompt = build_prompt(text, sources)

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "maxOutputTokens": 1500
        }
    }

    last_error = None

    for attempt in range(MAX_RETRIES):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{GEMINI_URL}?key={GEMINI_API_KEY}",
                    json=payload
                )

                # If 429, check if it's RPM (retry) or daily quota (stop immediately)
                if response.status_code == 429:
                    error_body = response.json()
                    error_msg  = str(error_body).lower()

                    # Daily quota exhausted — retrying just burns more quota, stop now
                    if "quota" in error_msg or "daily" in error_msg or "exhausted" in error_msg:
                        raise Exception(
                            "Gemini daily quota exhausted. "
                            "Resets at 1:30 PM IST tomorrow, or switch to gemini-2.5-flash-lite."
                        )

                    # RPM limit — wait and retry
                    wait = BASE_DELAY * (2 ** attempt)  # 15s, 30s, 60s, 120s
                    print(f"[Gemini] RPM limit hit — waiting {wait}s (attempt {attempt + 1}/{MAX_RETRIES})")
                    await asyncio.sleep(wait)
                    last_error = f"RPM rate limited after {MAX_RETRIES} retries"
                    continue

                response.raise_for_status()
                data = response.json()

                # Parse Gemini response
                raw_text = data["candidates"][0]["content"]["parts"][0]["text"]

                # Strip markdown code fences if Gemini wraps in ```json
                raw_text = raw_text.strip()
                if raw_text.startswith("```"):
                    raw_text = raw_text.split("```")[1]
                    if raw_text.startswith("json"):
                        raw_text = raw_text[4:]

                parsed = json.loads(raw_text.strip())

                claims = [
                    Claim(
                        claim=c["claim"],
                        verdict=c["verdict"],
                        reasoning=c["reasoning"]
                    )
                    for c in parsed.get("claims", [])
                ]

                return GeminiResult(
                    score=parsed["score"],
                    verdict=parsed["verdict"],
                    explanation=parsed["explanation"],
                    claims=claims,
                    suggestions=parsed.get("suggestions", [])
                )

        except json.JSONDecodeError as e:
            raise Exception(f"Gemini returned invalid JSON: {e}")

        except Exception as e:
            last_error = str(e)
            if attempt < MAX_RETRIES - 1:
                wait = BASE_DELAY * (2 ** attempt)
                print(f"[Gemini] Error: {e} — retrying in {wait}s")
                await asyncio.sleep(wait)

    raise Exception(f"Gemini failed after {MAX_RETRIES} attempts: {last_error}")