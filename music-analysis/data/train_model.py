import csv
import sys
from pathlib import Path

import joblib
import librosa
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split

from audio_features import SAMPLE_RATE, extract_features


BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "mood_model.joblib"


def main():
    if len(sys.argv) != 2:
        print("Usage: python train_model.py data/labels.csv")
        raise SystemExit(1)

    csv_path = Path(sys.argv[1])
    if not csv_path.is_absolute():
        csv_path = BASE_DIR / csv_path

    features = []
    labels = []

    with csv_path.open("r", newline="", encoding="utf-8") as csv_file:
        reader = csv.DictReader(csv_file)

        if not {"path", "label"}.issubset(reader.fieldnames or []):
            raise ValueError("CSV lezem fih columns: path,label")

        for row in reader:
            audio_path = Path(row["path"])
            if not audio_path.is_absolute():
                audio_path = BASE_DIR / audio_path

            if not audio_path.exists():
                print(f"File not found, skipping: {audio_path}")
                continue

            print(f"Analyzing: {audio_path.name}")

            y, sample_rate = librosa.load(
                str(audio_path),
                sr=SAMPLE_RATE,
                mono=True,
            )

            vector = extract_features(y, sample_rate)
            features.append(vector)
            labels.append(row["label"].strip().lower())

    if len(features) < 10:
        raise ValueError(
            "Lezem 3la a9al 10 ghaneyet validin lel test initial. "
            "El résultat yتحسّن b données akther w mizanin bin el labels."
        )

    if len(set(labels)) < 2:
        raise ValueError("Lezem 3andek 2 mood classes wala akther.")

    x_train, x_test, y_train, y_test = train_test_split(
        features,
        labels,
        test_size=0.3,
        random_state=42,
        stratify=labels,
    )

    model = RandomForestClassifier(
        n_estimators=300,
        class_weight="balanced",
        random_state=42,
    )

    model.fit(x_train, y_train)

    predictions = model.predict(x_test)

    print("\nEvaluation 3la test split:")
    print(classification_report(y_test, predictions, zero_division=0))

    bundle = {
        "model": model,
        "labels": sorted(set(labels)),
    }

    joblib.dump(bundle, MODEL_PATH)
    print(f"\nModel saved to: {MODEL_PATH}")


if __name__ == "__main__":
    main()

