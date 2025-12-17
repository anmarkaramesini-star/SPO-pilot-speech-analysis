import os
from shutil import copyfile
import torch
from speechbrain.pretrained import SpeakerDiarization

# Φάκελοι
INPUT_FOLDER = "speech_only_chunks"
PILOT_FOLDER = "pilot_chunks"
ATCO_FOLDER = "atco_chunks"

os.makedirs(PILOT_FOLDER, exist_ok=True)
os.makedirs(ATCO_FOLDER, exist_ok=True)

# Φόρτωση pretrained μοντέλου diarization
diar_model = SpeakerDiarization.from_hparams(
    source="speechbrain/spkrec‑ecapa‑xvectordiarization",
    savedir="tmp_spk_diar"
)

for filename in sorted(os.listdir(INPUT_FOLDER)):
    if not filename.endswith(".wav"):
        continue

    wav_path = os.path.join(INPUT_FOLDER, filename)
    print(f"\n➡️ Processing: {filename}")

    # Εκτέλεση diarization
    try:
        diar_output = diar_model.diarize_file(wav_path)

        # Άθροισε συνολική διάρκεια για κάθε speaker
        speaker_durations = {}
        for segment in diar_output["speech_segments"]:
            spk = segment["label"]
            dur = segment["stop"] - segment["start"]
            speaker_durations[spk] = speaker_durations.get(spk, 0) + dur

        # Αν δεν υπάρχουν segments, skip
        if not speaker_durations:
            print("   ⚠️ No speakers found, skipping.")
            continue

        # Κράτα τον speaker με το μεγαλύτερο duration ως “pilot”
        pilot_label = max(speaker_durations, key=lambda k: speaker_durations[k])
        print(f"   📌 Speaker durations: {speaker_durations}, pilot={pilot_label}")

        # Αντιστοίχιση και αντιγραφή
        for segment in diar_output["speech_segments"]:
            spk = segment["label"]
            # Αν θες να κάνεις trim/split μέσα στο audio χωριστά, μπορούμε να το προσθέσουμε
            src = wav_path
            dst_folder = PILOT_FOLDER if spk == pilot_label else ATCO_FOLDER
            copyfile(src, os.path.join(dst_folder, filename))
            print(f"    🗂 {filename} → {'pilot' if spk == pilot_label else 'ATCO'}")

    except Exception as e:
        print(f"   ❌ Error diarizing {filename}: {e}")

