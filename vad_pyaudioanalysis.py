import os
import wave
from pyAudioAnalysis import audioSegmentation as aS
from pyAudioAnalysis import audioBasicIO
from shutil import copyfile

INPUT_FOLDER = "audio_chunks"
OUTPUT_FOLDER = "speech_only_chunks"

def is_valid_wav(filepath):
    try:
        with wave.open(filepath, 'rb') as wf:
            return wf.getnchannels() > 0
    except:
        return False

os.makedirs(OUTPUT_FOLDER, exist_ok=True)
files = sorted([f for f in os.listdir(INPUT_FOLDER) if f.endswith(".wav")])

kept = 0
total = 0

for f in files:
    full_path = os.path.join(INPUT_FOLDER, f)

    if not is_valid_wav(full_path):
        print(f"[!] Κατεστραμμένο WAV: {f}")
        continue

    try:
        res = audioBasicIO.read_audio_file(full_path)

        if isinstance(res, (list, tuple)) and len(res) >= 2:
            Fs, x, *_ = res  # <- εδώ η μαγεία
        else:
            print(f"[!] Μη έγκυρα δεδομένα: {f}")
            continue

        flags, _ = aS.silence_removal(
            x, Fs,
            0.050, 0.050,
            smooth_window=0.5,
            weight=0.3,
            plot=False
        )

        total += 1

        if len(flags) > 0:
            copyfile(full_path, os.path.join(OUTPUT_FOLDER, f))
            kept += 1
            print(f"[✓] Ομιλία: {f}")
        else:
            print(f"[ ] Σιωπή: {f}")

    except Exception as e:
        print(f"[!] Σφάλμα στην επεξεργασία {f}: {e}")

print(f"\n➡️  Κρατήθηκαν {kept} από {total} αρχεία.")
