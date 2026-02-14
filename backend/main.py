from fastapi import FastAPI, File, UploadFile, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv
import os
import fitz  # PyMuPDF

# --------------------------------------------------
# Load environment variables
# --------------------------------------------------
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("❌ GEMINI_API_KEY is missing in .env file")

genai.configure(api_key=GEMINI_API_KEY)

# --------------------------------------------------
# Auto-pick Gemini model that supports generateContent
# --------------------------------------------------
def get_available_model():
    for m in genai.list_models():
        if "generateContent" in getattr(m, "supported_generation_methods", []):
            print(f"✅ Using model: {m.name}")
            return m.name
    raise ValueError("❌ No supported Gemini model found")

MODEL_NAME = get_available_model()

# --------------------------------------------------
# FastAPI app
# --------------------------------------------------
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------
# Request model
# --------------------------------------------------
class QueryData(BaseModel):
    age: int
    location: str
    gender: str
    query: str

# --------------------------------------------------
# Health check
# --------------------------------------------------
@app.get("/")
def home():
    return {"message": "HealNet API is running!"}

# --------------------------------------------------
# SEARCH SCHEMES
# --------------------------------------------------
@app.post("/search")
async def search_schemes(data: QueryData):
    prompt = f"""
User Details:
Age: {data.age}
Location: {data.location}
Gender: {data.gender}

Question: {data.query}

Task:
Suggest at most 2 relevant Indian government health schemes.

Output rules:
- Use bullet points only
- Each scheme in ONE line
- Keep total response within 5 lines
- Bold scheme names
- No long explanations
"""
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        answer = model.generate_content(prompt).text.strip()
        return {"answer": answer}
    except Exception as e:
        return {"error": str(e)}

# --------------------------------------------------
# CHECK INSURANCE (PDF)
# --------------------------------------------------
@app.post("/check-insurance")
async def check_insurance(
    age: int = Form(...),
    location: str = Form(...),
    gender: str = Form(...),
    query: str = Form(...),
    pdf: UploadFile = File(...)
):
    try:
        # Save PDF temporarily
        pdf_path = f"temp_{pdf.filename}"
        with open(pdf_path, "wb") as f:
            f.write(await pdf.read())

        # Extract text
        doc = fitz.open(pdf_path)
        pdf_text = "".join(page.get_text() for page in doc)
        doc.close()

        prompt = f"""
User Details:
Age: {age}
Location: {location}
Gender: {gender}

Insurance Document Text:
{pdf_text[:4000]}

Question: {query}

Task:
- Say YES or NO if the insurance covers the query
- Explain in bullet points
- Highlight important notes in **bold**
- If NOT covered, suggest up to 2 relevant Indian government schemes
- Keep total response within 6 lines
-If YES,state how much money covered
"""

        model = genai.GenerativeModel(MODEL_NAME)
        answer = model.generate_content(prompt).text.strip()

        return {"answer": answer}

    except Exception as e:
        return {"error": str(e)}
