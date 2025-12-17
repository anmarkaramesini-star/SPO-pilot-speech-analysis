import os
import wave
import matplotlib.pyplot as plt
from pyAudioAnalysis import audioSegmentation as aS
from pyAudioAnalysis import audioBasicIO
from shutil import copyfile

# === ΡΥΘΜΙΣΕΙΣ ===
INPUT_FOLDER = "audio_chunks"
OUTPUT_FOLDER = "speech_only_chunks_005"
ENERGY_THRESHOLD = 0.05   # 🔴 ΕΔΩ Η ΑΛΛΑΓΗ

# === Έλεγχος αν το WAV είναι έγκυρο ===
def is_valid_wav(filepath):
    try:
        with wave.open(filepath, 'rb') as wf:
            return wf.getnchannels() > 0
    except:
        return False

# === Δημιουργία φακέλου εξόδου ===
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# === Λίστα αρχείων ===
files = sorted([f for f in os.listdir(INPUT_FOLDER) if f.endswith(".wav")])

kept = 0
total = 0

for f in files:
    full_path = os.path.join(INPUT_FOLDER, f)

    if not is_valid_wav(full_path):
        print(f"[!] Κατεστραμμένο WAV: {f}")
        continue

    try:
        Fs, x = audioBasicIO.read_audio_file(full_path)

        if x is None or Fs is None:
            print(f"[!] Άκυρα δεδομένα: {f}")
            continue

        # === ΝΕΟ FIGURE ώστε να ελέγχουμε τον τίτλο ===
        fig = plt.figure(figsize=(10, 6))
        fig.suptitle(
            f"File: {f} | ENERGY_THRESHOLD = {ENERGY_THRESHOLD}",
            fontsize=14
        )

        # === VAD + Οπτικοποίηση ===
        flags, _ = aS.silence_removal(
            x, Fs,
            0.050, 0.050,
            smooth_window=0.5,
            weight=ENERGY_THRESHOLD,
            plot=True
        )

        plt.show()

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
