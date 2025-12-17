import os
import wave
from pyAudioAnalysis import audioSegmentation as aS
from pyAudioAnalysis import audioBasicIO
from shutil import copyfile
import matplotlib.pyplot as plt

INPUT_FOLDER = "audio_chunks"

def is_valid_wav(filepath):
    try:
        with wave.open(filepath, 'rb') as wf:
            return wf.getnchannels() > 0
    except:
        return False

def run_vad(threshold, plot_debug=True):
    OUTPUT_FOLDER = f"speech_chunks_{str(threshold).replace('.', '')}"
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
            Fs, x = audioBasicIO.read_audio_file(full_path)

            flags, _ = aS.silence_removal(
                x, Fs,
                0.050, 0.050,
                smooth_window=0.5,
                weight=threshold,
                plot=plot_debug  # Εδώ γίνεται το visual debugging
            )

            total += 1

            if len(flags) > 0:
                copyfile(full_path, os.path.join(OUTPUT_FOLDER, f))
                kept += 1
                print(f"[✓] Ομιλία: {f}")
            else:
                print(f"[ ] Σιωπή: {f}")

        except Exception as e:
            print(f"[!] Σφάλμα στο {f}: {e}")

    print(f"\n➡️  Κρατήθηκαν {kept} από {total} αρχεία (Threshold: {threshold})")
