import httpx
import os
from models import IBMResult

IBM_API_KEY = os.getenv("IBM_API_KEY")
IBM_NLU_URL = os.getenv("IBM_NLU_URL")
IBM_VERSION = "2022-04-07"


async def extract_keywords(text: str) -> IBMResult:
    """
    Calls IBM Watson NLU to extract keywords, entities,
    sentiment and categories from the given text.
    """

    endpoint = f"{IBM_NLU_URL}/v1/analyze?version={IBM_VERSION}"
    
    payload = {
        "text": text,
        "features": {
            "keywords":   { "limit": 5 },
            "entities":   { "limit": 5 },
            "sentiment":  {},
            "categories": { "limit": 3 }
        }
    }
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            endpoint,
            json=payload,
            auth=("apikey", IBM_API_KEY)   # IBM uses BasicAuth
        )
        response.raise_for_status()
        data = response.json()
    
    # Parse the response into IBMResult
    keywords   = [kw["text"] for kw in data.get("keywords", [])]
    entities   = [en["text"] for en in data.get("entities", [])]
    sentiment  = data.get("sentiment", {}).get("document", {}).get("label", "neutral")
    categories = [cat["label"].split("/")[-1] for cat in data.get("categories", [])]
    
    return IBMResult(
        keywords=keywords,
        entities=entities,
        sentiment=sentiment,
        categories=categories
    )


    pass