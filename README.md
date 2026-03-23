# 🔍 TruthLens v2.0
### AI-Powered Misinformation Detection — Browser Extension

> Built with IBM Watson NLU · Google Custom Search · Gemini 2.5 Flash · FastAPI · React

---

## 📖 Overview

TruthLens v2.0 is an upgraded browser extension that fact-checks any text in real-time using a 3-stage AI pipeline. Paste any claim, news snippet, or social media post and get an instant credibility verdict backed by live web evidence.

**Winner — Hack2Skill Vision Hackathon 2025** · Best Browser Extension · AI for Social Good

---

## 🆕 What's New in v2.0

| Feature | v1.0 | v2.0 |
|--------|------|------|
| UI | Popup window | Sidebar panel |
| Scanning | Manual paste only | Click any paragraph on the page |
| Backend | Node.js | Python + FastAPI |
| Search | Single site | 6 fact-checking sites in parallel |
| Response | Basic verdict | Score + verdict + claims + suggestions + sources |
| Error handling | None | Retry logic with quota detection |

---

## 🧠 How the AI Works

```
User text
    ↓
① IBM Watson NLU
    → Extracts keywords, entities, sentiment, categories
    ↓
② Google Custom Search (parallel across 6 sites)
    → reuters.com · bbc.com · apnews.com
    → factcheck.org · snopes.com · ndtv.com
    ↓
③ Gemini 2.5 Flash
    → Compares text against live evidence
    → Returns structured verdict
    ↓
Score (0–100) + Verdict + Explanation + Claims + Suggestions + Sources
```

---

## ✨ Features

- **Credibility Score** — 0 to 100 with animated progress bar
- **Verdict Classification** — ✅ Trustworthy / ⚠️ Suspicious / ❌ Misinformation
- **Claim Breakdown** — Each individual claim marked as Supported / Contradicted / Unverified
- **Verification Suggestions** — 3 specific ways to verify the content yourself
- **Live Sources** — Clickable links to real articles used as evidence
- **Keyword + Sentiment Analysis** — Powered by IBM Watson NLU
- **Paragraph Click Scanning** — Click any paragraph on any webpage to fact-check it
- **Dark / Light Mode** — Saved to local storage
- **Retry Logic** — Handles API rate limits gracefully

---

## 🗂️ Project Structure

```
TRUTHLENS-2/
├── backend/
│   ├── services/
│   │   ├── gemini.py         # Gemini 2.5 Flash — verdict analysis
│   │   ├── ibm.py            # IBM Watson NLU — keyword extraction
│   │   └── search.py         # Google Custom Search — evidence gathering
│   ├── .env                  # API keys (never commit this)
│   ├── .env.example          # Template for env setup
│   ├── main.py               # FastAPI app + routes
│   ├── models.py             # Pydantic request/response models
│   └── requirements.txt
│
└── src/                      # React frontend (Vite)
    ├── components/
    │   ├── ChatInput.jsx
    │   └── ChatMessage.jsx
    ├── assets/
    ├── App.jsx               # Main chat UI + API integration
    ├── App.css
    ├── main.jsx
    ├── index.css
    └── background.js         # Chrome extension service worker
```
---

## ⚙️ Setup

### 1. Clone the repo

```bash
git clone https://github.com/Dikshyan/TruthLensV2.git
cd TruthLensV2
```

### 2. Backend setup

```bash
cd backend
pip install -r requirements.txt
```

Create your `.env` file:

```env
IBM_API_KEY=your_ibm_api_key
IBM_NLU_URL=https://api.us-south.natural-language-understanding.watson.cloud.ibm.com/instances/YOUR_INSTANCE_ID

GOOGLE_API_KEY=your_google_api_key
GOOGLE_SEARCH_CX=your_custom_search_engine_id

GEMINI_API_KEY=your_gemini_api_key
```

Start the server:

```bash
uvicorn main:app --reload
```

Server runs at `http://localhost:8000`
Interactive API docs at `http://localhost:8000/docs`

### 3. Extension setup

1. Open Chrome → go to `chrome://extensions`
2. Enable **Developer mode** (top right)
3. Click **Load unpacked**
4. Select the `extension/` folder

---

## 🔑 API Keys Required

| Service | Where to get it |
|---------|----------------|
| **IBM Watson NLU** | [IBM Cloud](https://cloud.ibm.com) → Create NLU instance → Credentials |
| **Google Custom Search** | [Google Cloud Console](https://console.cloud.google.com) → APIs → Custom Search API |
| **Google CX ID** | [Programmable Search Engine](https://programmablesearchengine.google.com) → Your engine → Setup |
| **Gemini** | [Google AI Studio](https://aistudio.google.com) → Get API Key |

---

## 🧪 Testing the API

**Health check:**
```bash
curl http://localhost:8000/health
```

**Fact-check a claim:**
```bash
curl -X POST http://localhost:8000/api/check \
  -H "Content-Type: application/json" \
  -d '{"text": "The moon landing in 1969 was faked by NASA."}'
```

**Example response:**
```json
{
  "score": 12,
  "verdict": "Misinformation",
  "explanation": "This claim is contradicted by overwhelming evidence...",
  "keywords": ["moon landing", "NASA", "1969"],
  "entities": ["NASA"],
  "sentiment": "negative",
  "claims": [
    {
      "claim": "The moon landing was faked",
      "verdict": "Contradicted",
      "reasoning": "Multiple independent sources confirm the Apollo 11 mission."
    }
  ],
  "suggestions": [
    "Visit NASA's official Apollo archive at nasa.gov",
    "Check independent verification from international space agencies",
    "Read peer-reviewed research on lunar samples returned from the mission"
  ],
  "sources": [...]
}
```

---

## ⚠️ Rate Limits

| Service | Free Tier Limit |
|---------|----------------|
| Gemini 2.5 Flash | 10 RPM · 250 requests/day |
| Google Custom Search | 100 queries/day |
| IBM Watson NLU | 10,000 items/month |

> Gemini daily quota resets at **1:30 AM IST**. To increase limits, enable billing on Google Cloud (no charges until you exceed free quota).

---


## 🌐 Adding to Chrome

### Step 1 — Build the frontend
```bash
pnpm run build
```
This generates a `dist/` folder.

### Step 2 — Load in Chrome
1. Open Chrome and go to `chrome://extensions`
2. Enable **Developer mode** (toggle in top right)
3. Click **Load unpacked**
4. Select the `dist/` folder from your project
5. TruthLens icon will appear in your Chrome toolbar

### Step 3 — Pin the extension
1. Click the puzzle piece icon 🧩 in Chrome toolbar
2. Find TruthLens and click the **pin** 📌 icon
3. TruthLens is now always visible in your toolbar

### Reloading after changes
Whenever you make changes to the frontend:
1. Run `pnpm run build` again
2. Go to `chrome://extensions`
3. Click the **refresh** 🔄 icon on the TruthLens card

> ⚠️ Make sure your backend is running at `http://localhost:8000` before using the extension.

---
## 📄 License

MIT License — feel free to fork and build on top of this.