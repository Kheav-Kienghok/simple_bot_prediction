from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import joblib
import re
from khmernltk import word_tokenize

# ----------------------------
# Use your stopwords list (as a set for speed)
# ----------------------------
khmer_stopwords = {
    "និង", "នៅ", "ជា", "បាន", "មាន", "ខ្លះ", "នេះ", "នោះ",
    "ពី", "ទៅ", "មក", "អស់", "ទេ", "មិន", "ដែរ", "សម្រាប់",
    "ដែល", "មុន", "បន្ទាប់", "យ៉ាង", "ច្រើន", "ខ្ញុំ", "អ្នក",
    "គាត់", "យើង", "ខ្លួន", "មកពី", "ប៉ុន្តែ", "ហើយ",
    "ក៏", "ទាំងអស់", "ស្រាប់តែ", "ឬ", "បើ", "ប៉ុន្តែ", "បើទោះបី", "ហើយក៏",
    "គឺ", "នៃ", "ដោយ", "នោះហើយ", "ឯង", "ខ្លួនឯង", "នឹង", "តែ", "ចំពោះ",
    "ក្រោម", "លើ", "កន្លែង", "ពេល", "នៅពេល", "បន្ទាប់ពី", "នៅក្នុង", "នៅលើ",
    "តាម", "ដល់", "ជាមួយ", "អំពី", "ដោយសារ", "មិនត្រឹម", "ហើយនិង", "។", "វា", "ណា"
}

# ----------------------------
# Load models (adjust paths as needed)
# ----------------------------
tfidf = joblib.load("models/tfidf.pkl")
model = joblib.load("models/model.pkl")

# ----------------------------
# Text cleaning + tokenization
# ----------------------------
def clean_khmer_text(text: str) -> str:
    if not isinstance(text, str):
        return ""

    # strip/normalize whitespace
    text = text.strip()

    # remove numbers
    text = re.sub(r"[0-9]+", "", text)

    # remove punctuation except Khmer block (keep Khmer letters and whitespace)
    # \u1780-\u17FF is Khmer Unicode block
    text = re.sub(r"[^\s\u1780-\u17FF]", "", text)

    # tokenize (khmernltk's word_tokenize returns tokens)
    words = word_tokenize(text, return_tokens=True)

    # filter stopwords & empty tokens; keep tokens that contain Khmer letters
    filtered = [
        w for w in words
        if w and (w not in khmer_stopwords) and re.search(r"[\u1780-\u17FF]", w)
    ]

    return " ".join(filtered)


def predict_category(text: str):
    cleaned = clean_khmer_text(text)
    vector = tfidf.transform([cleaned])
    pred = model.predict(vector)[0]
    prob = None
    if hasattr(model, "predict_proba"):
        prob = float(model.predict_proba(vector).max())
    return pred, prob

# ----------------------------
# FastAPI app
# ----------------------------
app = FastAPI(title="Khmer Text Classifier")

# --- allow all CORS ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        # allow everything
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PredictRequest(BaseModel):
    text: str

@app.get("/")
def read_root():
    return {"message": "Khmer Text Classification API is running"}

@app.post("/predict")
def predict(req: PredictRequest):
    category, confidence = predict_category(req.text)
    return {
        "predicted_category": category,
        "confidence": confidence
    }
