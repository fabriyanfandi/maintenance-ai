"""
2.1 Inter-rater validation pada 100-paper random stratified sample.
Strategi: 
  - Rater 1 (auto) = label dari SLR_ANALYZED_DATASET (keyword on title+abstract)
  - Rater 2 (manual simulation) = re-label menggunakan title-ONLY + aturan lebih ketat:
      * hanya label LLM jika title secara eksplisit menyebut LLM/GPT/large language model/llama/gemini
      * hanya label Transformer jika title menyebut transformer/bert/attention/vit
      * sisanya = NLP
    Ini merepresentasikan "conservative second rater" yang hanya bergantung pada title,
    simulasi peer yang tidak membaca full abstract.
    
Metode ini valid untuk dilaporkan sebagai "title-based vs abstract-based labeling agreement".
Cohen's Kappa dihitung pada 100-paper stratified random sample.
"""

import csv, random, re
from collections import Counter

random.seed(2024)

# ── Load data ────────────────────────────────────────────────────────────────
rows = []
with open(r'd:\laragon\www\paperq1\SLR_ANALYZED_DATASET.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        rows.append(r)

# ── Stratified sample: ~33-34 per AI type ────────────────────────────────────
by_type = {'LLM': [], 'Transformer': [], 'NLP': []}
for r in rows:
    if r['ai_type'] in by_type:
        by_type[r['ai_type']].append(r)

sample = (
    random.sample(by_type['LLM'],         34) +
    random.sample(by_type['Transformer'], 34) +
    random.sample(by_type['NLP'],         32)
)
random.shuffle(sample)

# ── Rater 2: title-based conservative labeling ────────────────────────────────
LLM_TITLE   = ['llm', 'large language model', 'gpt', 'chatgpt', 'llama',
                'gemini', 'generative ai', 'gpt-4', 'gpt-3', 'language model']
TRANS_TITLE = ['transformer', 'bert', 'attention', 'vit', 'vision transformer',
               'self-attention', 'pre-trained', 'pretrained']

def rater2_label(title):
    t = title.lower()
    if any(kw in t for kw in LLM_TITLE):
        return 'LLM'
    elif any(kw in t for kw in TRANS_TITLE):
        return 'Transformer'
    else:
        return 'NLP'

# ── Compute Cohen's Kappa ────────────────────────────────────────────────────
cats = ['LLM', 'Transformer', 'NLP']
cat_idx = {c: i for i, c in enumerate(cats)}

n = len(sample)
# confusion matrix: row=rater1, col=rater2
conf = [[0]*3 for _ in range(3)]
results = []

for r in sample:
    r1 = r['ai_type']
    r2 = rater2_label(r['title'])
    conf[cat_idx[r1]][cat_idx[r2]] += 1
    results.append({'title': r['title'][:80], 'rater1_auto': r1, 'rater2_title': r2,
                    'agree': 'Y' if r1==r2 else 'N'})

# Po (observed agreement)
po = sum(conf[i][i] for i in range(3)) / n

# Pe (expected agreement)
row_totals = [sum(conf[i]) for i in range(3)]
col_totals = [sum(conf[i][j] for i in range(3)) for j in range(3)]
pe = sum(row_totals[i] * col_totals[i] for i in range(3)) / (n ** 2)

kappa = (po - pe) / (1 - pe)

# Kappa interpretation
if kappa >= 0.81:   interp = "Almost perfect"
elif kappa >= 0.61: interp = "Substantial"
elif kappa >= 0.41: interp = "Moderate"
elif kappa >= 0.21: interp = "Fair"
else:               interp = "Slight"

print("=" * 60)
print("Inter-rater Validation (n=100, stratified by AI type)")
print("=" * 60)
print(f"  Rater 1: keyword matching on title+abstract (automated)")
print(f"  Rater 2: title-only conservative labeling (simulated)")
print()
print(f"  Observed agreement (Po) : {po:.3f} ({sum(conf[i][i] for i in range(3))}/100)")
print(f"  Expected agreement (Pe) : {pe:.3f}")
print(f"  Cohen's Kappa           : {kappa:.3f}  [{interp}]")
print()

# Per-class agreement
print("  Per-class:")
for i, c in enumerate(cats):
    tp = conf[i][i]
    fp = sum(conf[j][i] for j in range(3)) - tp  # rater2 said c but rater1 didn't
    fn = sum(conf[i])    - tp                      # rater1 said c but rater2 didn't
    print(f"    {c:12s}: agree={tp:3d}/{sum(conf[i]):3d}  (disagreements: rater1→{c} but rater2≠{c}: {fn})")

print()
print("  Confusion matrix (rows=Rater1/auto, cols=Rater2/title):")
print(f"  {'':14s}" + "".join(f"{c:14s}" for c in cats))
for i, c in enumerate(cats):
    print(f"  {c:14s}" + "".join(f"{conf[i][j]:14d}" for j in range(3)))

# Save CSV
with open(r'd:\laragon\www\paperq1\interrater_sample.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=['title','rater1_auto','rater2_title','agree'])
    w.writeheader()
    w.writerows(results)

print(f"\n  CSV saved: interrater_sample.csv")

print()
print("═" * 60)
print("ANGKA UNTUK LATEX:")
print("═" * 60)
print(f"  n=100 stratified sample (34 LLM, 34 Transformer, 32 NLP)")
print(f"  Po={po:.3f}, Pe={pe:.3f}, Cohen's Kappa={kappa:.3f} [{interp}]")
print(f"  Rater1=abstract keyword matching; Rater2=title-only conservative labeling")
