"""
2.2 Quality assessment upgrade: tambah Q6 (validation method) dan Q7 (dataset realism).
Juga perbaiki Fisher test menggunakan proporsi decision support Pre vs Post-2022 (semua AI).
"""

import csv
from collections import Counter, defaultdict

rows = []
with open(r'd:\laragon\www\paperq1\SLR_ANALYZED_DATASET.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        rows.append(r)

# ── Q6: Validation method ─────────────────────────────────────────────────────
Q6_VALID = [
    'cross-validation', 'cross validation', 'k-fold', 'kfold',
    'leave-one-out', 'train-test split', 'train/test', 'held-out',
    'holdout', 'test set', 'validation set', 'ablation study',
    'generalization', '10-fold', '5-fold',
]

# ── Q7: Real-world / industrial dataset ──────────────────────────────────────
Q7_REAL = [
    'real-world', 'real world', 'industrial', 'in-field', 'field data',
    'production data', 'operational data', 'plant data', 'actual',
    'collected from', 'deployed', 'industry partner',
]

# Reload existing quality scores + recompute with Q6+Q7
Q1_METHOD = ['bert','gpt','gpt-4','gpt-3','llama','transformer','lstm','cnn',
    'random forest','svm','xgboost','vit','attention','autoencoder','rag',
    'fine-tun','pretrain','resnet','large language model','deep learning','neural network']
Q2_DATASET = ['cwru','case western','phm','nasa','pronostia','femto','ieee phm',
    'mfpt','gearbox','bearing dataset','hdfs','bgl','spirit','thunderbird',
    'loghub','openstack','wind turbine dataset','benchmark dataset']
Q3_METRIC  = ['accuracy','f1','f1-score','precision','recall','auc','roc','rmse',
    'mae','mse','r2','mcc','bleu','rouge','classification report']
Q4_TASK    = ['fault detection','fault diagnosis','anomaly detection','predictive maintenance',
    'prognostic','remaining useful life','rul','condition monitoring','health monitoring',
    'failure prediction','root cause']
Q5_EXPERIMENT = ['experiment','baseline','outperform','compared to','compared with',
    'state-of-the-art','sota','ablation','evaluation','benchmark','results show',
    'results demonstrate','proposed method']

def score7(title, abstract):
    text = (title + ' ' + abstract).lower()
    q1 = int(any(kw in text for kw in Q1_METHOD))
    q2 = int(any(kw in text for kw in Q2_DATASET))
    q3 = int(any(kw in text for kw in Q3_METRIC))
    q4 = int(any(kw in text for kw in Q4_TASK))
    q5 = int(any(kw in text for kw in Q5_EXPERIMENT))
    q6 = int(any(kw in text for kw in Q6_VALID))
    q7 = int(any(kw in text for kw in Q7_REAL))
    total = q1+q2+q3+q4+q5+q6+q7
    if total >= 5:   grade = 'High'
    elif total >= 3: grade = 'Medium'
    else:            grade = 'Low'
    return q1,q2,q3,q4,q5,q6,q7,total,grade

scored = []
for r in rows:
    q1,q2,q3,q4,q5,q6,q7,total,grade = score7(r.get('title',''), r.get('abstract',''))
    scored.append({'title': r['title'], 'year': r.get('year',''),
        'ai_type': r.get('ai_type',''), 'application': r.get('application',''),
        'q1':q1,'q2':q2,'q3':q3,'q4':q4,'q5':q5,'q6':q6,'q7':q7,
        'total_score':total,'quality_grade':grade})

n = len(scored)
gc = Counter(s['quality_grade'] for s in scored)
high,med,low = gc['High'],gc['Medium'],gc['Low']

print("=" * 60)
print("Quality Assessment v2 (7 criteria, 0-7 scale)")
print("=" * 60)
for crit, key in [('Q1 Method','q1'),('Q2 Dataset','q2'),('Q3 Metric','q3'),
                  ('Q4 Task','q4'),('Q5 Experiment','q5'),
                  ('Q6 Validation','q6'),('Q7 Real-world','q7')]:
    c = sum(s[key] for s in scored)
    print(f"  {crit:16s}: {c:4d}/{n}  ({c/n*100:.1f}%)")

print(f"\n  High  (5-7): {high:4d}  ({high/n*100:.1f}%)")
print(f"  Medium(3-4): {med:4d}  ({med/n*100:.1f}%)")
print(f"  Low   (0-2): {low:4d}  ({low/n*100:.1f}%)")

print()
by_type = defaultdict(list)
for s in scored:
    by_type[s['ai_type']].append(s['total_score'])
print("  By AI type:")
for ai in ['LLM','Transformer','NLP']:
    vals = by_type[ai]
    avg = sum(vals)/len(vals)
    hq  = sum(1 for v in vals if v>=5)
    print(f"    {ai:12s}: avg={avg:.2f}  high={hq}/{len(vals)} ({hq/len(vals)*100:.1f}%)")

# Save updated CSV
with open(r'd:\laragon\www\paperq1\quality_scores_v2.csv','w',newline='',encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=scored[0].keys())
    w.writeheader()
    w.writerows(scored)

# ── Fixed Fisher test: decision-support share Pre vs Post-2022 (all papers) ──
print()
print("=" * 60)
print("Fisher exact: decision-support proportion Pre vs Post-2022 (all papers)")
print("=" * 60)
try:
    from scipy.stats import fisher_exact
    pre_dec   = sum(1 for r in rows if r['era']=='Pre-2022'  and r['application']=='decision')
    pre_ndec  = sum(1 for r in rows if r['era']=='Pre-2022'  and r['application']!='decision')
    post_dec  = sum(1 for r in rows if r['era']=='Post-2022' and r['application']=='decision')
    post_ndec = sum(1 for r in rows if r['era']=='Post-2022' and r['application']!='decision')
    table = [[pre_dec, pre_ndec],[post_dec, post_ndec]]
    or_, p_ = fisher_exact(table, alternative='less')
    pre_tot  = pre_dec  + pre_ndec
    post_tot = post_dec + post_ndec
    print(f"  Pre-2022 : decision={pre_dec}/{pre_tot} ({pre_dec/pre_tot*100:.1f}%)")
    print(f"  Post-2022: decision={post_dec}/{post_tot} ({post_dec/post_tot*100:.1f}%)")
    print(f"  OR={or_:.3f}, p={p_:.4f}")
    print(f"  → {'Significant increase (p<0.05)' if p_<0.05 else 'Not significant'}")
    fisher_str = f"OR={or_:.2f}, p={p_:.4f}"
except ImportError:
    print("  scipy not available")
    fisher_str = "N/A"

print()
print("═" * 60)
print("ANGKA UNTUK LATEX:")
print("═" * 60)
print(f"  Q6 pass rate: {sum(s['q6'] for s in scored)}/{n} ({sum(s['q6'] for s in scored)/n*100:.1f}%)")
print(f"  Q7 pass rate: {sum(s['q7'] for s in scored)}/{n} ({sum(s['q7'] for s in scored)/n*100:.1f}%)")
print(f"  High (5-7): {high} ({high/n*100:.1f}%),  Medium: {med} ({med/n*100:.1f}%),  Low: {low} ({low/n*100:.1f}%)")
print(f"  Fisher (decision Pre vs Post): {fisher_str}")
