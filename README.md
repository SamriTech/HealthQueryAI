## HealthAI – Ethiopia Health Data Dashboard

An AI-powered health analytics dashboard for Ethiopia that lets you query national health data in **natural language (Amharic, Afaan Oromo, or English)** via text or voice.  
The app translates your request, runs smart SQL queries against a SQLite data warehouse, and returns **interactive charts and tables**.

### Features
- **Conversational querying**
  - Ask health questions in Amharic, Afaan Oromo, or English.
  - Text chat powered by Groq LLM.
- **Voice queries**
  - Record audio in the browser.
  - Backend uses Whisper STT, translates with Gemini, then runs the same analytics pipeline.
- **Smart analytics engine**
  - Semantic layer maps regions, diseases, and vaccines to **dimension-table IDs**.
  - Dynamically builds SQL against fact tables: `fact_disease`, `fact_vaccination`, `fact_hospital`, `fact_population`.
  - Returns chart-ready data with human-readable labels.
- **Interactive visuals**
  - Auto-detects appropriate chart type (line / bar / pie / table).
  - Built with `react-chartjs-2` and `chart.js`.
- **Modern UI**
  - React + Vite + Tailwind CSS.
  - Sidebar with recent queries, chat pane, and an analysis stage for visuals and tables.

---

### Tech Stack
- **Frontend**
  - React (Vite)
  - Tailwind CSS 4
  - Axios
  - `react-chartjs-2`, `chart.js`
  - `lucide-react` icons

- **Backend**
  - FastAPI
  - SQLite (star-schema with fact/dim tables)
  - Groq (LLM – `llama-3.3-70b-versatile`)
  - Google Gemini (translation + multilingual handling)
  - OpenAI Whisper (speech-to-text)

---

### Project Structure (simplified)
- `frontend/`
  - `src/App.jsx` – main layout & state (chat, activeData, session).
  - `src/components/Sidebar.jsx` – app branding + recent user queries.
  - `src/components/ChatInterface.jsx` – text input, mic recording, message list.
  - `src/components/AnalysisStage.jsx` – chart/table toggle and summary cards.
  - `src/components/ChartDisplay.jsx` – chart rendering logic.
  - `src/components/TableDisplay.jsx` – tabular view of query results.
- `backend/`
  - `main.py` – FastAPI app, AI orchestration & SQL builder.
  - `database/health_data.db` – SQLite database (expected location).
  - `.env` – API keys (not committed; create locally).

---

### Prerequisites
- **Node.js** (LTS) and npm or pnpm
- **Python 3.10+**
- Local SQLite database at `backend/../database/health_data.db` with the expected schema:
  - `dim_region(region_id, region_name, …)`
  - `dim_disease(disease_id, disease_name, …)`
  - `dim_vaccine(vaccine_id, vaccine_name, …)`
  - `fact_disease`, `fact_vaccination`, `fact_hospital`, `fact_population` using those IDs.

---

### Backend – Setup & Run

1. **Create and activate a virtual environment (recommended):**
   ```bash
   cd backend
   python -m venv .venv
   source .venv/Scripts/activate  # on Windows (Git Bash)
   # or: .venv\Scripts\activate   # in cmd / PowerShell
   ```

2. **Install dependencies (example):**
   If you don’t already have a `requirements.txt`, create one containing at least:
   ```text
   fastapi
   uvicorn[standard]
   groq
   google-generativeai
   openai-whisper
   python-dotenv
   python-multipart
   ```
   Then install:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set environment variables:**
   Create `backend/.env`:
   ```text
   GROQ_API_KEY=your_groq_api_key_here
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. **Run FastAPI server:**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

The key endpoints:
- `POST /api/chat` – text chat interface
- `POST /api/voice` – voice query interface (WebM audio)
- `POST /api/reset` – reset per-session context

---

### Frontend – Setup & Run

1. **Install dependencies:**
   ```bash
   cd frontend
   npm install
   ```

2. **Start Vite dev server:**
   ```bash
   npm run dev
   ```

3. **Open the app:**
   By default Vite runs on `http://localhost:5173`.  
   The frontend is configured (in `App.jsx`) to talk to the backend at:
   - `http://localhost:8000/api/chat`
   - `http://localhost:8000/api/voice`

Make sure the backend is running before you start sending queries.

---

### How to Use
- **Text queries**
  - Type a question like:
    - “Show malaria cases in Oromia from 2015 to 2022”
    - “ምን ያህል የኤችአይቪ ጉዳይ ነበር በአዲስ አበባ በ2020?”
    - “Dhiibbaa TB Oromiyaa keessatti waggaa 2018–2022”
  - Press Enter or click the send icon.
  - The chart/table panel will populate if data exists.

- **Voice queries**
  - Click the mic icon in the input bar to start recording.
  - Speak your question in Amharic, Afaan Oromo, or English.
  - Click again to stop; the backend will:
    - Transcribe (Whisper),
    - Translate/normalize (Gemini),
    - Build and execute SQL (Groq + SQLite),
    - Return charts/tables plus a natural-language explanation.

- **Switch views**
  - Use the “CHART / TABLE” toggle in the analysis panel to switch formats.

---

### Configuration Notes
- **CORS** is configured in `backend/main.py` to allow `*` origins for local development.
- The backend assumes a **specific SQLite schema**. If you change table or column names, you must update:
  - `get_semantic_context()`
  - The SQL builder in `process_query()`.
- `ROW_LIMIT` in `main.py` controls the maximum number of records returned per query.

---

### Future Improvements (Ideas)
- Authentication and user-specific saved dashboards.
- Export analysis as PDF/CSV.
- More robust error messaging and fallback visualizations.
- Fine-tuned health-specific LLM prompts and guardrails.

---

### License

Add your preferred license here (e.g., MIT, Apache 2.0) if you plan to open-source the project.
