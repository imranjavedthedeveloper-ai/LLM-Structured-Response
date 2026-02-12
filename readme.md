# LLM Structured Response API

A FastAPI backend that processes user queries, classifies them using a rule-based NLP engine, and generates structured JSON responses via OpenAI's GPT-4o-mini.

## Key Project Updates
- **NLP Policy Engine**: Now uses `spaCy` for sophisticated linguistic classification instead of simple string matching.
- **Structured Outputs**: Uses OpenAI’s latest `.beta.chat.completions.parse` for guaranteed Pydantic schema adherence.
- **Session Management**: Automatically generates a unique UUID for every request and tracks history in Redis.

---

## Features
- **NLP Modality Classification**: Uses lemmatization and token analysis to determine the best response format.
- **Strict Schema Validation**: Powered by Pydantic and OpenAI Structured Outputs.
- **Async Redis Integration**: Stores query history per session.
- **Robust Error Handling**: Automatic retry mechanism with a structured fallback response.
- **Dockerized**: Fully containerized with a pre-configured SpaCy environment.

---

## Modality Logic (The Policy Engine)
The system uses `engine.py` to classify queries into three categories:

| Modality | Logic / Triggers |
|----------|-----------------|
| `visual_only` | If the query requests a list/count greater than 5 items. |
| `voice_and_visual` | If query contains visual keywords (`compare`, `vs`, `map`) or requires explanation (`why`, `how`, `history`). |
| `voice_only` | System commands (`call`, `set`, `stop`) or short informational queries. |

---

## Tech Stack
- **FastAPI**: Web framework.
- **spaCy (en_core_web_sm)**: NLP-based query analysis.
- **OpenAI SDK**: GPT-4o-mini structured generation.
- **Pydantic v2**: Data validation and settings.
- **Redis (Async)**: Session storage.
- **Docker**: Containerization (Python 3.12-slim).

---

## Project Structure
```
.
├── engine.py              # NLP Policy Engine (spaCy logic)
├── llm.py                 # Llm_Classifier class & OpenAI integration
├── main.py                # FastAPI entry point & CORS config
├── models.py              # Pydantic schemas (Query, LLMStructuredResponse)
├── redis_client.py        # Async Redis helpers (rpush)
├── routes.py              # API endpoint definitions
├── Dockerfile             # Python 3.12 + SpaCy model setup
├── docker-compose.yml     # Web and Redis service orchestration
└── requirements.txt       # Project dependencies
```

---

## Getting Started

### 1. Environment Variables
Create a `.env` file in the root directory:
```env
API_KEY=your_openai_api_key
REDIS_URL=redis://redis:6379/0
```

### 2. Run with Docker
This is the recommended way to run the app as it handles the SpaCy model installation automatically.

```bash
docker-compose up --build
```
- **API URL**: `http://localhost:8000`
- **Docs**: `http://localhost:8000/docs`

---

## API Reference

### POST `/generate/response`
Processes a question and returns a structured response.

**Request Body:**
```json
{
  "question": "Compare Python vs Javascript"
}
```

**Workflow:**
1. **Assign Session**: A UUID is generated for the request.
2. **Classify**: `PolicyEngine` analyzes the text (result: `voice_and_visual`).
3. **Log**: The query is saved to Redis under `session:{uuid}:queries`.
4. **LLM Call**: OpenAI generates a JSON response matching the `LLMStructuredResponse` schema.

**Successful Response:**
```json
{
  "modality": "voice_and_visual",
  "short_answer": "Python and Javascript serve different primary purposes.",
  "detailed_answer": "Python is preferred for backend and data science, while Javascript is the standard for web interactivity.",
  "items": [
    "Python: Clean syntax, focus on readability",
    "JS: Event-driven, asynchronous nature"
  ]
}
```

---

## Local Development (Without Docker)

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

2. **Run Redis**:
   Ensure you have a local Redis server running on port 6379.

3. **Start Server**:
   ```bash
   uvicorn main:app --reload --port 5000
   ```

---

## Error Handling & Fallbacks
The `Llm_Classifier` includes a retry loop:
1. **Attempt 1**: Standard prompt with modality instruction.
2. **Attempt 2**: If validation fails, it issues a "CRITICAL" retry prompt.
3. **Final Fallback**: If both fail, it returns a safe, hardcoded JSON object to prevent the frontend from breaking:
   ```json
   {
     "modality": "voice_only",
     "short_answer": "I encountered a technical error...",
     "detailed_answer": "The system failed to validate the structured response twice.",
     "items": null
   }
   ```
