import os
from shutil import copyfile
import torch
import numpy as np
from sklearn.cluster import KMeans
from speechbrain.pretrained import SpeakerRecognition

# === Φάκελοι ===
INPUT_FOLDER = "speech_only_chunks"
PILOT_FOLDER = "pilot_chunks"
ATCO_FOLDER = "atco_chunks"

os.makedirs(PILOT_FOLDER, exist_ok=True)
os.makedirs(ATCO_FOLDER, exist_ok=True)

# === Μοντέλο speaker embedding ===
embedding_model = SpeakerRecognition.from_hparams(
    source="speechbrain/spkrec-ecapa-voxceleb",
    savedir="pretrained_ecapa"
)

# === Εξαγωγή embeddings ===
embeddings = []
files = []

for filename in sorted(os.listdir(INPUT_FOLDER)):
    if not filename.endswith(".wav"):
        continue

    full_path = os.path.join(INPUT_FOLDER, filename)

    try:
        emb = embedding_model.encode_batch(full_path)
        emb = emb.squeeze().detach().cpu().numpy()
        embeddings.append(emb)
        files.append(filename)

        print(f"[✓] Εξήχθη embedding για {filename}")

    except Exception as e:
        print(f"[!] Σφάλμα στο {filename}: {e}")

# === Αν δεν υπάρχουν αρχεία, σταμάτα ===
if len(embeddings) < 2:
    print("❌ Δεν υπάρχουν αρκετά embeddings για clustering.")
    exit()

# === Clustering (2 groups: pilot vs ATCO) ===
X = np.vstack(embeddings)
kmeans = KMeans(n_clusters=2, random_state=42)
labels = kmeans.fit_predict(X)

# === Υπολογισμός πιο συχνού label => θεωρείται ομιλία πιλότου ===
from collections import Counter
label_counts = Counter(labels)
pilot_label = label_counts.most_common(1)[0][0]

print(f"\n📌 Pilot label: {pilot_label} (based on most frequent cluster)")

# === Αντιγραφή αρχείων ===
for filename, label in zip(files, labels):
    src = os.path.join(INPUT_FOLDER, filename)
    dst = os.path.join(PILOT_FOLDER if label == pilot_label else ATCO_FOLDER, filename)
    copyfile(src, dst)
    print(f"    🗂 {filename} → {'pilot' if label == pilot_label else 'ATCO'}")

print("\n✅ Ο διαχωρισμός ολοκληρώθηκε.")
