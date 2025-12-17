import webrtcvad
import os
import collections
import contextlib
import wave
from shutil import copyfile

# === ΡΥΘΜΙΣΕΙΣ ===
INPUT_FOLDER = "audio_chunks"
OUTPUT_FOLDER = "speech_only_chunks"
VAD_MODE = 2  # 0 = πιο ευαίσθητο, 3 = πιο αυστηρό
FRAME_DURATION = 30  # σε ms (πρέπει να είναι 10, 20 ή 30)

# === Δημιουργία φακέλου εξόδου ===
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# === Ανάγνωση .wav αρχείου ===
def read_wave(path):
    with contextlib.closing(wave.open(path, 'rb')) as wf:
        num_channels = wf.getnchannels()
        assert num_channels == 1  # πρέπει να είναι mono
        sample_width = wf.getsampwidth()
        assert sample_width == 2
        sample_rate = wf.getframerate()
        assert sample_rate == 16000
        pcm_data = wf.readframes(wf.getnframes())
        return pcm_data, sample_rate

# === Κόψιμο ήχου σε μικρά καρέ ===
def frame_generator(frame_duration_ms, audio, sample_rate):
    n = int(sample_rate * (frame_duration_ms / 1000.0) * 2)
    offset = 0
    while offset + n < len(audio):
        yield audio[offset:offset + n]
        offset += n

# === Εφαρμογή VAD ===
def contains_speech(audio_path):
    audio, sample_rate = read_wave(audio_path)
    vad = webrtcvad.Vad(VAD_MODE)
    frames = frame_generator(FRAME_DURATION, audio, sample_rate)
    frames = list(frames)

    speech_frames = sum(1 for frame in frames if vad.is_speech(frame, sample_rate))
    ratio = speech_frames / len(frames)
    return ratio > 0.3  # Αν πάνω από 30% είναι ομιλία

# === Κύρια λογική ===
def main():
    files = sorted(os.listdir(INPUT_FOLDER))
    total = 0
    kept = 0

    for file in files:
        if not file.endswith(".wav"):
            continue
        path = os.path.join(INPUT_FOLDER, file)
        total += 1
        if contains_speech(path):
            copyfile(path, os.path.join(OUTPUT_FOLDER, file))
            kept += 1
            print(f"[✓] Ομιλία: {file}")
        else:
            print(f"[ ] Σιωπή: {file}")

    print(f"\n➡️  Κρατήθηκαν {kept} από {total} αρχεία με βάση την ομιλία.")

if __name__ == "__main__":
    main()
