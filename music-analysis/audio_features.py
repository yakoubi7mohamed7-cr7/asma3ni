import librosa
import numpy as np

SAMPLE_RATE = 22050


def extract_features(y, sample_rate=SAMPLE_RATE):
    y = np.asarray(y, dtype=np.float32)

    if y.size == 0:
        raise ValueError("Audio is empty.")

    tempo = float(librosa.feature.tempo(y=y, sr=sample_rate)[0])
    energy = float(np.mean(librosa.feature.rms(y=y)))
    spectral_centroid = float(
        np.mean(librosa.feature.spectral_centroid(y=y, sr=sample_rate))
    )
    mfcc = librosa.feature.mfcc(y=y, sr=sample_rate, n_mfcc=13)
    mfcc_means = np.mean(mfcc, axis=1)

    return np.concatenate(
        ([tempo, energy, spectral_centroid], mfcc_means)
    ).astype(float)
