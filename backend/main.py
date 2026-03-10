import os
import json
import sqlite3
import uuid
import shutil
from typing import Dict, List, Any, Tuple, Optional

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from groq import Groq
import google.generativeai as genai
import whisper
import dotenv

dotenv.load_dotenv()

app = FastAPI()

# Add your Vercel URL here
origins = [
    "https://health-query-ai-zdgb.vercel.app/",
    "http://localhost:3000", # for local testing
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# Config
ROW_LIMIT = 1000
DB_REL_PATH = "../database/health_data.db"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

# AI Models (Load globally so they don't block every request)
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
translation_model = genai.GenerativeModel('gemini-1.5-flash')
whisper_model = whisper.load_model("small") # Use 'base' or 'small' for speed

SESSION_STORE: Dict[str, Dict[str, Any]] = {}


def get_db_connection():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "../database/health_data.db")
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

# ---------------------------------------------------------
# SELF-DISCOVERING SEMANTIC LAYER
# ---------------------------------------------------------
def get_semantic_context():
    """Queries dimension tables to tell the LLM exactly what IDs exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    schema = {"regions": {}, "diseases": {}, "vaccines": {}}
    
    cursor.execute("SELECT region_id, region_name FROM dim_region")
    schema["regions"] = {row["region_id"]: row["region_name"] for row in cursor.fetchall()}
    
    cursor.execute("SELECT disease_id, disease_name FROM dim_disease")
    schema["diseases"] = {row["disease_id"]: row["disease_name"] for row in cursor.fetchall()}
    
    cursor.execute("SELECT vaccine_id, vaccine_name FROM dim_vaccine")
    schema["vaccines"] = {row["vaccine_id"]: row["vaccine_name"] for row in cursor.fetchall()}
    
    conn.close()
    return schema

async def extract_metadata_with_groq(prompt: str):
    schema = get_semantic_context()
    
    # The prompt forces the LLM to output IDs, bridging the semantic gap natively
    system_prompt = f"""
    You are an AI data architect for Ethiopia's health database.
    Your job is to translate user natural language into Database IDs based on the following context.
    
    VALID DATABASE ENTITIES & THEIR IDs:
    - Regions: {json.dumps(schema['regions'])}
    - Diseases: {json.dumps(schema['diseases'])}
    - Vaccines: {json.dumps(schema['vaccines'])}

    RULES:
    1. Resolve synonyms (e.g., "capital" -> Addis Ababa ID, "TB" -> Tuberculosis ID).
    2. Output ONLY the integer IDs for regions, diseases, and vaccines. Do NOT output strings for these.
    3. Determine the correct fact_table ("fact_disease", "fact_vaccination", "fact_hospital", "fact_population").
    
    JSON Output Format:
    {{
      "response_text": "Friendly string",
      "fact_table": "fact_disease",
      "region_ids": [int],
      "disease_ids": [int],
      "vaccine_ids": [int],
      "years": [int],
      "intent": "line" | "bar" | "pie" | "table"
    }}
    """

    try:
        chat_completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            temperature=0,
            response_format={"type": "json_object"}
        )
        return json.loads(chat_completion.choices[0].message.content)
    except Exception as e:
        print(f"Groq Error: {e}")
        return None

# ---------------------------------------------------------
# SMART SQL BUILDER (core logic used by both text and voice)
# ---------------------------------------------------------
async def process_query(user_prompt: str, session_id: str) -> dict:
    """Core query pipeline: LLM → IDs → SQL → rows."""

    # 1. AI Introspection & Resolution
    meta = await extract_metadata_with_groq(user_prompt)
    if not meta:
        raise HTTPException(status_code=500, detail="AI Extraction failed")

    # 2. Chit-chat check (no structured entities)
    has_filters = any(
        [
            meta.get("region_ids"),
            meta.get("disease_ids"),
            meta.get("years"),
            meta.get("vaccine_ids"),
        ]
    )
    if not has_filters:
        return {
            "chat_message": meta.get(
                "response_text", "How can I help you with Ethiopia's health data?"
            ),
            "suggested_chart": None,
            "data": [],
            "session_id": session_id,
        }

    # 3. Context merge (session-based memory using IDs)
    ctx = SESSION_STORE.get(
        session_id,
        {
            "region_ids": [],
            "disease_ids": [],
            "vaccine_ids": [],
            "years": [],
            "fact_table": "fact_disease",
        },
    )
    merged = {
        "region_ids": meta.get("region_ids") or ctx.get("region_ids", []),
        "disease_ids": meta.get("disease_ids") or ctx.get("disease_ids", []),
        "vaccine_ids": meta.get("vaccine_ids") or ctx.get("vaccine_ids", []),
        "years": meta.get("years") or ctx.get("years", []),
        "fact_table": meta.get("fact_table") or ctx.get("fact_table", "fact_disease"),
    }
    SESSION_STORE[session_id] = merged

    # 4. Build SQL with joins so the frontend gets readable columns
    table = merged["fact_table"]
    params: List[Any] = []

    if table == "fact_disease":
        select_stmt = """
            SELECT d.disease_name, r.region_name, f.year, f.total_cases, f.total_deaths, f.recovery_rate 
            FROM fact_disease f
            JOIN dim_disease d ON f.disease_id = d.disease_id
            JOIN dim_region r ON f.region_id = r.region_id
        """
    elif table == "fact_vaccination":
        select_stmt = """
            SELECT v.vaccine_name, r.region_name, f.year, f.vaccinated_population, f.coverage_percentage
            FROM fact_vaccination f
            JOIN dim_vaccine v ON f.vaccine_id = v.vaccine_id
            JOIN dim_region r ON f.region_id = r.region_id
        """
    elif table == "fact_hospital":
        select_stmt = """
            SELECT r.region_name, f.year, f.number_of_hospitals, f.available_beds, f.doctors_count, f.nurses_count
            FROM fact_hospital f
            JOIN dim_region r ON f.region_id = r.region_id
        """
    else:  # fact_population
        select_stmt = """
            SELECT r.region_name, f.year, f.total_population, f.male_population, f.female_population
            FROM fact_population f
            JOIN dim_region r ON f.region_id = r.region_id
        """

    query_parts: List[str] = [f"{select_stmt} WHERE 1=1"]

    # Region filter
    if merged["region_ids"]:
        placeholders = ",".join(["?"] * len(merged["region_ids"]))
        query_parts.append(f"AND f.region_id IN ({placeholders})")
        params.extend(merged["region_ids"])

    # Disease filter
    if merged["disease_ids"] and table == "fact_disease":
        placeholders = ",".join(["?"] * len(merged["disease_ids"]))
        query_parts.append(f"AND f.disease_id IN ({placeholders})")
        params.extend(merged["disease_ids"])

    # Vaccine filter
    if merged["vaccine_ids"] and table == "fact_vaccination":
        placeholders = ",".join(["?"] * len(merged["vaccine_ids"]))
        query_parts.append(f"AND f.vaccine_id IN ({placeholders})")
        params.extend(merged["vaccine_ids"])

    # Year filter
    if merged["years"]:
        if len(merged["years"]) >= 2:
            query_parts.append("AND f.year BETWEEN ? AND ?")
            params.extend([min(merged["years"]), max(merged["years"])])
        else:
            query_parts.append("AND f.year = ?")
            params.append(merged["years"][0])

    final_sql = " ".join(query_parts) + " ORDER BY f.year ASC LIMIT ?"
    params.append(ROW_LIMIT)

    # 5. Execute
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(final_sql, params)
        rows = cursor.fetchall()
        conn.close()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"SQL execution error: {e}")

    return {
        "chat_message": meta.get(
            "response_text", "Here is the data based on your query."
        ),
        "suggested_chart": meta.get("intent", "table"),
        "data": [dict(row) for row in rows],
        "session_id": session_id,
    }


# -------------------------
# MULTILINGUAL BRIDGE
# -------------------------
async def translate_to_english(text: str) -> Tuple[str, str]:
    """Uses Gemini to detect language and translate to English."""
    prompt = f"""
    You are a professional medical translator. 
    Input: "{text}"
    Task: 
    1. Identify if the language is Amharic (am), Oromo (om), or English (en).
    2. Translate the input into a clear, concise English medical data request (e.g., "Show malaria cases in Oromia").
    3. If the input is English, set lang to "en" and keep the original text.
    Return ONLY a JSON object: {{"lang": "am|om|en", "english": "translated text"}}
    """
    try:
        response = translation_model.generate_content(prompt)
        clean_text = response.text.replace('```json', '').replace('```', '').strip()
        data = json.loads(clean_text)
        return data.get("lang", "en"), data.get("english", text)
    except Exception as e:
        print(f"Translation parsing error: {e}")
        return "en", text # Fallback to English if parsing fails

async def translate_to_native(text: str, target_lang: str) -> str:
    """Translates the response back to the user's native language."""
    if target_lang == "en":
        return text
    prompt = f"Translate this health data summary naturally into language code '{target_lang}' (am=Amharic, om=Oromo): '{text}'"
    response = translation_model.generate_content(prompt)
    return response.text.strip()

# -------------------------
# API endpoints
# -------------------------
@app.post("/api/chat")
async def chat_engine(payload: Dict[str, Any]):
    user_prompt = payload.get("prompt", "").strip()
    session_id = payload.get("session_id") or str(uuid.uuid4())
    
    if not user_prompt:
        raise HTTPException(status_code=400, detail="No prompt provided")
    

    # 1. ALWAYS call the Multilingual Bridge
    # This ensures Oromo (Latin script) and Amharic are always detected correctly.
    lang, english_text = await translate_to_english(user_prompt)

    # 2. Process via AI/SQL Engine
    chat_response = await process_query(english_text, session_id)
    
    # 3. CONDITIONAL BACK-TRANSLATION
    # Only translate back if the original input wasn't English
    if lang != "en" and chat_response.get("chat_message"):
        chat_response["chat_message"] = await translate_to_native(chat_response["chat_message"], lang)
    
    return chat_response

@app.post("/api/voice")
async def voice_engine(
    audio: UploadFile = File(...), session_id: Optional[str] = Form(None)
):
    if not session_id:
        session_id = str(uuid.uuid4())

    # 1. Save audio temporarily
    file_path = f"temp_{audio.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(audio.file, buffer)

    try:
        file_size = os.path.getsize(file_path)
        print(f"DEBUG: Received audio. Size: {file_size} bytes") 

        # If it's too small, don't even bother calling Whisper
        if file_size < 1000: 
            return {"chat_message": "Audio was too short or silent.", "data": [], "session_id": session_id}

        # 2. STT (Whisper)
        result = whisper_model.transcribe(file_path, task="transcribe")
        original_text = result["text"].strip()

        # Optimization: Delete the file as soon as we have the text
        if os.path.exists(file_path):
            os.remove(file_path)
        
        if not original_text:
            return {"chat_message": "Could not hear any speech. Please try again.", "data": [], "session_id": session_id}

        # 3. Detect & Translate to English using Gemini
        lang, english_text = await translate_to_english(original_text)

        # 4. Process via AI/SQL Engine
        chat_response = await process_query(english_text, session_id)

      # 4. Translate back ONLY if it's not English
        if lang != "en" and chat_response.get("chat_message"):
            chat_response["chat_message"] = await translate_to_native(chat_response["chat_message"], lang)
        
        # Add the transcribed text so the frontend can display what was heard
        chat_response["transcribed_text"] = original_text
        return chat_response


    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

@app.post("/api/reset")
async def reset_context(payload: dict):
    session_id = payload.get("session_id", "")
    if session_id in SESSION_STORE:
        del SESSION_STORE[session_id]
    return {"status": "success", "session_id": session_id}