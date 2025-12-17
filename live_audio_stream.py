import subprocess
import time
from pydub import AudioSegment
from datetime import datetime
import os

# === ΡΥΘΜΙΣΕΙΣ ===
STREAM_URL = "https://s1-bos.liveatc.net/eidw8"  # Το stream από Dublin
CHUNK_DURATION = 10  # Διάρκεια κάθε αρχείου (σε δευτερόλεπτα)
OUTPUT_FOLDER = "audio_chunks"  # Όνομα φακέλου εξόδου

# === ΔΗΜΙΟΥΡΓΙΑ ΦΑΚΕΛΟΥ ===
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def record_chunk(counter):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] Καταγραφή chunk #{counter}")

    output_file = f"{OUTPUT_FOLDER}/chunk_{counter:04d}.wav"

    # Εκτελεί την εντολή ffmpeg για να πάρει 10 δευτερόλεπτα από το stream
    cmd = [
        "ffmpeg",
        "-y",  # overwrite αν υπάρχει ήδη το αρχείο
        "-i", STREAM_URL,
        "-t", str(CHUNK_DURATION),
        "-acodec", "pcm_s16le",
        "-ar", "16000",  # 16kHz
        "-ac", "1",      # Mono
        output_file
    ]

    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"[✓] Αποθηκεύτηκε: {output_file}")

def main():
    print("Ξεκινάει η λήψη του ήχου από το LiveATC...")
    counter = 0
    try:
        while True:
            record_chunk(counter)
            counter += 1
    except KeyboardInterrupt:
        print("\n[✋] Τερματισμός από τον χρήστη.")

if __name__ == "__main__":
    main()
