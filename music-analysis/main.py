import os
import tempfile

import librosa
import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile

app = FastAPI(title="MoodWave Music Analysis API")

ALLOWED_EXTENSIONS = {
    ".mp3",
    ".wav",
    ".ogg",
    ".flac",
    ".m4a",
    ".aac",
}

MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB


def describe_music(tempo: float, energy: float) -> str:
    """
    Prototype heuristic only.
    This is not a trained mood classifier.
    """
    if energy >= 0.12 and tempo >= 115:
        return "high-energy"

    if energy < 0.07 and tempo < 90:
        return "calm"

    if tempo >= 115:
        return "fast-paced"

    if energy < 0.08:
        return "soft"

    return "steady"


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/analyze")
async def analyze_audio(file: UploadFile = File(...)):
    filename = file.filename or "audio-file"
    extension = os.path.splitext(filename)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=415,
            detail="File type not supported. Use MP3, WAV, OGG, FLAC, M4A, or AAC.",
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="The file is larger than 25 MB.",
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension,
        ) as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        # N7awlou el audio mono w sample rate 22050
        y, sample_rate = librosa.load(
            temp_path,
            sr=22050,
            mono=True,
            duration=180,
        )

        if y.size == 0:
            raise HTTPException(
                status_code=400,
                detail="Could not read audio from this file.",
            )

        duration_seconds = float(
            librosa.get_duration(y=y, sr=sample_rate)
        )

        # Energy estimate men RMS
        rms_values = librosa.feature.rms(y=y)[0]
        energy = float(np.mean(rms_values))

        # Tempo estimate
        tempo_values = librosa.feature.tempo(
            y=y,
            sr=sample_rate,
        )
        tempo = float(np.asarray(tempo_values).reshape(-1)[0])

        # Spectral centroid: estimation lel brightness mta3 el son
        centroid_values = librosa.feature.spectral_centroid(
            y=y,
            sr=sample_rate,
        )[0]
        spectral_centroid_hz = float(np.mean(centroid_values))

        # MFCC features: n7adhrouhom lel analyse future
        mfcc_values = librosa.feature.mfcc(
            y=y,
            sr=sample_rate,
            n_mfcc=13,
        )
        mfcc_means = np.mean(mfcc_values, axis=1).tolist()

        result = {
            "filename": filename,
            "duration_seconds": round(duration_seconds, 2),
            "tempo_bpm": round(tempo, 2),
            "energy": round(energy, 4),
            "spectral_centroid_hz": round(spectral_centroid_hz, 2),
            "mood_hint": describe_music(tempo, energy),
            "confidence": "not_calculated",
            "note": (
                "Prototype estimate based on music features. "
                "It is not a psychological assessment."
            ),
            "features": {
                "mfcc_means": [
                    round(float(value), 4)
                    for value in mfcc_means
                ]
            },
        }

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=f"Could not analyze this audio file: {str(error)}",
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
