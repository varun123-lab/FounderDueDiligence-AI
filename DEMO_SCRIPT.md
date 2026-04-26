# FounderDueDiligence AI Demo Script

## 30-Second Setup

1. Start backend:

```bash
python3 -m uvicorn app.main:app --port 8000
```

2. Start frontend:

```bash
npm run dev
```

3. Open:

```text
http://127.0.0.1:5173
```

## Judge Flow

1. Say: "Angel investors get overloaded with decks. This gives them a first-pass diligence memo in minutes."
2. Click "Demo Mode" if no OpenAI key is configured.
3. Click "Load Sample Startup."
4. Click "Generate Demo Analysis."
5. Show the decision hero first:
   - Recommendation
   - Overall score
   - Confidence
   - Input quality
6. Scroll through:
   - Founder, market, product, traction scores
   - Red flags
   - Strengths
   - Missing evidence
   - Diligence questions
7. Click "Download Investment Memo."

## Strong Closing Line

"This is not trying to replace investor judgment. It compresses the first two hours of deal screening into a structured memo, with the exact questions an investor should ask next."

## Real Mode

For real startup analysis, add this to `.env` and restart the backend:

```bash
OPENAI_API_KEY=your_key_here
REQUIRE_OPENAI=true
VITE_REQUIRE_OPENAI=true
```
