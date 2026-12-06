from collections import Counter
from pathlib import Path
import os
import tempfile

import joblib
import librosa
import numpy as np
from audio_features import SAMPLE_RATE, extract_features
from fastapi import FastAPI, File, HTTPException, UploadFile

app = FastAPI(title="MoodWave Music Analysis API")

MODEL_PATH = Path(__file__).parent / "data" / "mood_model.joblib"

if not MODEL_PATH.exists():
    raise RuntimeError(
        "mood_model.joblib mouch mawjoud. "
        "Ranni train_model.py 9bal ma tchaggel el API."
    )

model_bundle = joblib.load(MODEL_PATH)
model = model_bundle["model"]

ALLOWED_EXTENSIONS = {
    ".mp3",
    ".wav",
    ".ogg",
    ".flac",
    ".m4a",
    ".aac",
}

MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB
CHUNK_SECONDS = 10


def describe_music(tempo: float, energy: float) -> str:
    """Wasf ta9ribi lel mousi9a; mouch ta7lil lel 7ala النفسيّة."""
    if energy >= 0.12 and tempo >= 115:
        return "high-energy"
    if energy < 0.07 and tempo < 90:
        return "calm"
    if tempo >= 115:
        return "fast-paced"
    if energy < 0.08:
        return "soft"
    return "steady"


@app.get("/")
def home():
    return {"message": "MoodWave Music Analysis API is running"}


@app.post("/analyze")
async def analyze_audio(file: UploadFile = File(...)):
    suffix = Path(file.filename or "").suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Format mta3 el fichier mouch ma9boul.",
        )

    audio_bytes = await file.read(MAX_FILE_SIZE + 1)

    if not audio_bytes:
        raise HTTPException(status_code=400, detail="El fichier feragh.")

    if len(audio_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="El fichier akber men 25 MB.")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as temp_file:
            temp_file.write(audio_bytes)
            temp_path = temp_file.name

        y, _ = librosa.load(temp_path, sr=SAMPLE_RATE, mono=True)

        if y.size == 0:
            raise HTTPException(status_code=400, detail="Ma najamtech n9ra el audio.")

        chunk_size = CHUNK_SECONDS * SAMPLE_RATE
        feature_rows = []

        for start in range(0, len(y), chunk_size):
            chunk = y[start : start + chunk_size]

            if chunk.size == 0:
                continue

            feature_rows.append(extract_features(chunk, SAMPLE_RATE))

        if not feature_rows:
            raise HTTPException(status_code=400, detail="Ma fama ch audio صالح للتحليل.")

        X = np.asarray(feature_rows, dtype=float)
        predictions = model.predict(X)
        mood = Counter(str(label) for label in predictions).most_common(1)[0][0]

        avg_tempo = float(np.mean(X[:, 0]))
        avg_energy = float(np.mean(X[:, 1]))

        return {
            "filename": file.filename,
            "mood": mood,
            "music_description": describe_music(avg_tempo, avg_energy),
            "tempo": round(avg_tempo, 2),
            "energy": round(avg_energy, 4),
            "analyzed_chunks": len(feature_rows),
            "note": "Hedha wasf lel mousi9a, mouch taشخيص wala ta7lil lel 7ala النفسيّة.",
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Saret mochkel waqt ta7lil el audio: {exc}",
        ) from exc
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
