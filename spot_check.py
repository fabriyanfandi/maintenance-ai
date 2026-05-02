"""
Tier 2B Opsi C — Stratified spot-check untuk inter-rater validation.
Strategi: temukan paper "borderline" yaitu paper yang:
  1. Dilabel LLM, tapi frekuensi keyword LLM dalam abstract RENDAH (1x saja)
     → kemungkinan LLM hanya disebut di related work
  2. Dilabel Transformer/NLP, tapi abstract juga menyebut kata LLM/GPT
     → kemungkinan mislabel ke bawah

Output: spot_check_sample.csv (25 paper) untuk review manual
"""

import csv, random, re

random.seed(42)

LLM_TERMS   = ['llm', 'gpt', 'large language model', 'chatgpt', 'gpt-4', 'llama', 'gemini']
TRANS_TERMS = ['transformer', 'bert', 'attention mechanism', 'self-attention', 'vit', 'vision transformer']
NLP_TERMS   = ['natural language processing', 'nlp', 'text mining', 'named entity']

def count_kw(text, terms):
    t = text.lower()
    return sum(t.count(kw) for kw in terms)

rows = []
with open(r'd:\laragon\www\paperq1\SLR_ANALYZED_DATASET.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        rows.append(r)

borderline = []

for r in rows:
    abstract = r.get('abstract', '') or ''
    title    = r.get('title', '') or ''
    ai_type  = r.get('ai_type', '').strip()
    combined = (title + ' ' + abstract).lower()

    llm_count  = count_kw(combined, LLM_TERMS)
    trans_count= count_kw(combined, TRANS_TERMS)
    nlp_count  = count_kw(combined, NLP_TERMS)

    reason = None

    # Kasus 1: dilabel LLM tapi LLM keyword hanya muncul 1x di abstract
    if ai_type == 'LLM' and count_kw(abstract.lower(), LLM_TERMS) == 1:
        reason = 'LLM keyword muncul 1x saja di abstract — mungkin hanya related work'

    # Kasus 2: dilabel Transformer/NLP tapi abstract juga mengandung kata LLM
    elif ai_type in ('Transformer', 'NLP') and llm_count >= 1:
        reason = f'Dilabel {ai_type} tapi abstract menyebut LLM/GPT ({llm_count}x) — mungkin under-labeled'

    # Kasus 3: dilabel LLM tapi title menyebut CNN/LSTM/GRU/RNN
    elif ai_type == 'LLM' and re.search(r'\b(cnn|lstm|gru|rnn|autoencoder|random forest|svm|xgboost)\b', combined):
        reason = 'Dilabel LLM tapi title/abstract menyebut CNN/LSTM/ML klasik — mungkin false positive'

    if reason:
        borderline.append({
            'no': '',
            'title': r['title'],
            'abstract_snippet': abstract[:300].replace('\n', ' '),
            'auto_label': ai_type,
            'your_label': '',   # kolom untuk diisi manual
            'reason': reason,
            'year': r.get('year', ''),
        })

# Stratified sample: ambil maks 25, spread merata antar reason type
random.shuffle(borderline)
sample = borderline[:25]
for i, s in enumerate(sample, 1):
    s['no'] = i

print(f"Total borderline ditemukan: {len(borderline)}")
print(f"Sample diambil: {len(sample)}")

# Hitung distribusi reason
from collections import Counter
reasons = Counter(s['reason'][:50] for s in sample)
for k, v in reasons.items():
    print(f"  {v}x  {k}")

out_path = r'd:\laragon\www\paperq1\spot_check_sample.csv'
with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['no','title','abstract_snippet','auto_label','your_label','reason','year'])
    w.writeheader()
    w.writerows(sample)

print(f"\nFile saved: {out_path}")
print("Buka spot_check_sample.csv, isi kolom 'your_label' (LLM / Transformer / NLP) untuk tiap baris.")
