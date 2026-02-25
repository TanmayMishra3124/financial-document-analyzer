# Financial Document Analyzer

## 1. Project Overview
The Financial Document Analyzer is a comprehensive, AI-powered system that processes corporate reports, financial statements, and investment documents. It leverages an advanced multi-agent architecture built on **CrewAI** and **Google's Gemini 2.0 Flash Lite** model to extract financial metrics, assess risks, and provide data-driven investment recommendations. 

To ensure the system works seamlessly in production environments, it employs an asynchronous, non-blocking backend powered by **FastAPI**, **Redis**, and **RQ (Redis Queue)**. This allows users to concurrently upload large financial PDFs without timing out the web client. Furthermore, a persistent **SQLite database** tracks all queued and finished analysis jobs, offering a fully history-tracked user experience.

---

## 2. Bugs Found, Resolutions, and Prompt Efficiency

During development and debugging, several critical issues were identified and resolved to make the system robust:

### Fixed Deterministic Bugs:
- **Dependency Conflicts (`pip`)**: The original project suffered from extreme backtracking conflicts on Apple Silicon (Python 3.13) largely due to strict versioning on `onnxruntime` and `crewai`. **Fix:** Replaced strict equal versions (`==`) with flexible minimums (`>=`) in `requirements.txt`.
- **Missing Models and Initialization**: The original codebase had `NameError` exceptions for undefined LLMs and threw `404 Not Found` errors for unsupported Groq/OpenAI endpoints. **Fix:** Hardcoded the LLM integration explicitly with valid Google Gemini 2.0 API standards and pulled the securely stored key from the `.env` file via `python-dotenv`.
- **Broken CrewAI Tools**: The default `PdfSearchTool` and `SerperDevTool` from the `crewai_tools` package induced severe Pydantic context errors. **Fix:** Rebuilt the logic entirely into a custom, isolated `@tool` decorator utilizing robust `pypdf` abstractions for deterministic text scraping.
- **Logical Execution Flow**: Originally, the agents were incorrectly configured or executed out of sequence, failing to pass context downstream. **Fix:** Hardcoded `Process.sequential` and sequenced the tasks strictly: Verify -> Analyze -> Risk Assess -> Invest.
- **Race Conditions**: During background job execution, RQ worker threads processed tasks faster than the SQLite database could ingest the initial upload records. **Fix:** Force-generated the UUIDs explicitly in Python immediately upon POST, injected the metadata via SQL `INSERT`, and *then* released the lock to the Redis Queue. 

### Improved Prompt Efficiency:
1. **Disabled LLM Memory**: CrewAI traditionally injects sweeping conversational histories into the LLM on every step (`memory=True`). This burned thousands of tokens on the Gemini Free Tier and triggered `429 Too Many Requests`. This was entirely stripped out.
2. **Shortened Contexts**: Agent `backstory`, `role`, and `goal` strings were heavily condensed to one-liners (e.g. *"Conservative, factual investment advisor"*), eliminating ambiguous "chatty" behaviors and saving tokens.
3. **Structured Pydantic Outputs**: Enforced `AnalysisOutput(BaseModel)` on the final task. This guarantees the LLM strictly returns lightweight JSON (`summary`, `recommendations`, `risks`) rather than expensive markdown essays.

---

## 3. Setup Instructions

### Prerequisites
- **Python**: 3.10+ (Recommended for best CrewAI compatibility)
- **Redis**: A running local or remote Redis server.

### Installation
1. Clone the repository and navigate to the project directory.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Environment Variables
Create a `.env` file in the root directory and add your Google API key:
```env
GEMINI_API_KEY=your_google_gemini_api_key_here
REDIS_URL=redis://localhost:6379  # Optional if running Redis on default local port
```

### How to Run
Because this project utilizes a background queue, you must start the pipeline in three parts:

**Terminal 1 (Redis):**
```bash
redis-server
```

**Terminal 2 (RQ Worker):**
```bash
source venv/bin/activate
python worker.py
```

**Terminal 3 (FastAPI Server):**
```bash
source venv/bin/activate
uvicorn main:app --reload
```

---

## 4. API Documentation

### 1. Submit Document for Analysis
**Endpoint:** `POST /analyze`
**Description:** Uploads a financial PDF and queues an AI analysis job in the background.

**Request Format:**
- Content-Type: `multipart/form-data`
- `file`: (Required) The PDF document upload.
- `query`: (Optional) Custom instructions. Default: *"Analyze this financial document for investment insights"*

**Response Format:**
```json
{
  "status": "queued",
  "job_id": "8b51d454-abcd-1234-xyz",
  "query": "Analyze this financial document for investment insights",
  "message": "Analysis started in background. Use /status/{job_id} to check progress."
}
```

### 2. Check Job Status
**Endpoint:** `GET /status/{job_id}`
**Description:** Retrieves the runtime status of an analysis job or the final output if finished.

**Request Format:**
- URL Parameter: `job_id` (String from the `/analyze` POST response)

**Response Format (If Pending):**
```json
{
  "status": "queued",
  "filename": "apple_q3_earnings.pdf",
  "query": "Analyze for risks.",
  "result": null,
  "created_at": "...",
  "updated_at": "..."
}
```

**Response Format (If Finished):**
```json
{
  "status": "finished",
  "filename": "apple_q3_earnings.pdf",
  "query": "Analyze for risks.",
  "result": {
      "summary": "Apple posted strong margins...",
      "recommendations": ["Hold the stock...", "Reinvest dividends..."],
      "risks": ["Supply chain constraints..."]
  },
  "created_at": "...",
  "updated_at": "..."
}
```

### 3. Retrieve Latest Jobs
**Endpoint:** `GET /jobs`
**Description:** Fetches a list of the 10 most recently submitted analysis queue requests from the SQLite database.

**Response Format:**
```json
{
  "jobs": [
    {
      "id": "8b51d454-...",
      "user_id": "anonymous_user",
      "filename": "tesla_q2.pdf",
      "status": "finished",
      "created_at": "2026-02-25 21:00:00"
    }
  ]
}
```
