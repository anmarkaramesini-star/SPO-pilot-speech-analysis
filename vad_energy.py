import os
import numpy as np
import soundfile as sf
from shutil import copyfile

INPUT_FOLDER = "audio_chunks"
OUTPUT_FOLDER = "speech_only_chunks"

ENERGY_THRESHOLD = 0.005  # <- ρυθμίζεται αν χρειαστεί

os.makedirs(OUTPUT_FOLDER, exist_ok=True)

files = sorted(f for f in os.listdir(INPUT_FOLDER) if f.endswith(".wav"))

kept = 0
total = 0

for f in files:
    path = os.path.join(INPUT_FOLDER, f)

    try:
        audio, sr = sf.read(path)

        if audio.ndim > 1:
            audio = audio.mean(axis=1)  # mono

        energy = np.sqrt(np.mean(audio**2))

        total += 1

        if energy > ENERGY_THRESHOLD:
            copyfile(path, os.path.join(OUTPUT_FOLDER, f))
            kept += 1
            print(f"[✓] Ομιλία ({energy:.5f}): {f}")
        else:
            print(f"[ ] Σιωπή ({energy:.5f}): {f}")

    except Exception as e:
        print(f"[!] Σφάλμα στο {f}: {e}")

print(f"\n➡️  Κρατήθηκαν {kept} από {total} αρχεία.")
