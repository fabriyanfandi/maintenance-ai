"""
Assign 'your_label' ke spot_check_sample.csv berdasarkan analisis judul + abstract,
lalu hitung agreement stats.
"""

import csv

# Keputusan label per no (berdasarkan baca title + abstract):
# LLM  = metode UTAMA adalah LLM/GPT/generative model
# Transformer = metode UTAMA adalah BERT/ViT/attention model (bukan generative)
# NLP  = metode UTAMA adalah NLP klasik (POS, TF-IDF, similarity, rule-based)

decisions = {
    1:  ('LLM',         'Title: "driven by LLM"; framework utama LLM walau ada hybrid CNN'),
    2:  ('LLM',         'Title: "GPT-Enhanced"; GPT adalah komponen inti metode'),
    3:  ('LLM',         'Title: "LLM-based Root Cause Analysis"; LLM jelas metode utama'),
    4:  ('Transformer', 'LOTL-hunter: decision fusion + digital twin; LLM hanya disebut 1x, metode utama bukan generative'),
    5:  ('Transformer', 'BGformer = Transformer + Bi-GRU; LLM 1x di abstract, bukan metode utama'),
    6:  ('LLM',         'Title: "LLM Assisted End-to-End Network Health Management"; LLM eksplisit di judul'),
    7:  ('LLM',         'Title: "driven by large language models"; auto-label Transformer salah, harus LLM'),
    8:  ('LLM',         'Abstract: "model hallucinations", laporan fault → generation task; LLM adalah backbone'),
    9:  ('LLM',         'Title: "LLM-Based Anomaly Detection"; meski ada CNN/LSTM pembanding, metode utama LLM'),
    10: ('LLM',         'Abstract: prompt generation + data insight; teknologi inti adalah large model'),
    11: ('LLM',         'Title: "TRACS-LLM: LLM-based..."; LLM jelas metode utama, CNN/LSTM hanya baseline'),
    12: ('LLM',         'Title: "Leveraging Large Language Models..."; auto-label NLP salah, harus LLM'),
    13: ('LLM',         'Title: "Based on Large Language Model"; LLM disebut 3x, auto-label Transformer salah'),
    14: ('NLP',         'Trace link recovery via multi-dimensional similarity; LLM 1x di related work; metode = NLP klasik'),
    15: ('LLM',         'Title: "LLM-Assisted PHM Framework"; LLM adalah komponen utama walau dikombinasi deep learning'),
    16: ('LLM',         'AI assistant memproses teks + suara; konteks menunjuk LLM sebagai engine'),
    17: ('NLP',         '"Part-of-speech and common-word features" = NLP klasik; LLM hanya disebut di related work'),
    18: ('Transformer', 'Knowledge fusion dari dokumen via Transformer; LLM 1x di abstract, bukan metode utama'),
    19: ('Transformer', 'Title: "Pre-trained Language Model-Based KG Embeddings"; PLM = BERT-style, bukan LLM generatif'),
    20: ('LLM',         'Autonomous failure maintenance + time series; LLM 1x tapi konteks menunjuk LLM sebagai core'),
    21: ('Transformer', 'Title: "Using BERT: A Transformer-Based Approach"; BERT = Transformer dalam taksonomi ini'),
    22: ('LLM',         'Title: "Large Model + RAG"; Retrieval-Augmented Generation = ciri khas LLM; auto-label Transformer salah'),
    23: ('Transformer', 'Knowledge graph + knowledge mining; LLM disebutkan tapi sebagai baseline yang diatasi; metode = Transformer'),
    24: ('Transformer', 'Title: "Pre-Trained Transformers"; LLM 1x mungkin di review; metode = pre-trained Transformer'),
    25: ('Transformer', 'Title: "Transformer-based Pre-trained Language Model"; BERT-style untuk code evaluation; LLM 1x salah tangkap'),
}

# Baca CSV asli
rows = []
with open(r'd:\laragon\www\paperq1\spot_check_sample.csv', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    for r in reader:
        rows.append(r)

# Assign label
for r in rows:
    no = int(r['no'])
    your_label, note = decisions[no]
    r['your_label'] = your_label
    r['note'] = note

# Simpan
out_fields = fieldnames + ['note']
with open(r'd:\laragon\www\paperq1\spot_check_sample.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=out_fields)
    w.writeheader()
    w.writerows(rows)

# Hitung agreement
agree = sum(1 for r in rows if r['auto_label'] == r['your_label'])
total = len(rows)
pct   = agree / total * 100

print(f"Total sample  : {total}")
print(f"Agree         : {agree}")
print(f"Disagree      : {total - agree}")
print(f"Agreement %   : {pct:.1f}%")
print()

# Breakdown per tipe perubahan
from collections import defaultdict
changes = defaultdict(int)
for r in rows:
    if r['auto_label'] != r['your_label']:
        changes[f"{r['auto_label']} → {r['your_label']}"] += 1

print("Pola koreksi:")
for k, v in sorted(changes.items(), key=lambda x: -x[1]):
    print(f"  {v}x  {k}")

print()
print("--- Catatan untuk teks Limitations ---")
print(f"Dari {total} paper borderline yang disampling secara purposif,")
print(f"agreement antara label otomatis dan review manual sebesar {pct:.0f}%.")
print(f"Koreksi terbanyak: {sorted(changes.items(), key=lambda x:-x[1])[0][0]} ({sorted(changes.items(), key=lambda x:-x[1])[0][1]} kasus).")
print("Karena sample adalah kasus borderline (purposive), agreement pada korpus keseluruhan diperkirakan lebih tinggi.")
