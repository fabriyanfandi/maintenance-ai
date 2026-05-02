"""
Statistical tests untuk SLR paper:
  1. Chi-square: AI type vs Application category
  2. Chi-square: AI type vs Era (Pre/Post-2022)
  3. Mann-Kendall trend test: annual publication count 2015-2025
  4. Fisher exact: LLM decision-support vs non-LLM decision-support (pre vs post-2022)
  5. Silhouette score untuk k=4 KMeans clustering
"""

import csv, math
from collections import Counter, defaultdict

# ── Load data ────────────────────────────────────────────────────────────────
rows = []
with open(r'd:\laragon\www\paperq1\SLR_ANALYZED_DATASET.csv', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        rows.append(r)

print(f"Total papers: {len(rows)}\n")

# ═══════════════════════════════════════════════════════════════════════════
# 1. Chi-square: AI type (LLM/Transformer/NLP) × Application category
# ═══════════════════════════════════════════════════════════════════════════

def chi_square(observed):
    """
    observed: dict of {(row, col): count}
    Returns chi2 statistic, degrees of freedom, p-value approximation.
    """
    rows_k = sorted(set(k[0] for k in observed))
    cols_k = sorted(set(k[1] for k in observed))
    n = sum(observed.values())
    row_totals = {r: sum(observed.get((r, c), 0) for c in cols_k) for r in rows_k}
    col_totals = {c: sum(observed.get((r, c), 0) for r in rows_k) for c in cols_k}
    chi2 = 0.0
    for r in rows_k:
        for c in cols_k:
            obs = observed.get((r, c), 0)
            exp = row_totals[r] * col_totals[c] / n
            if exp > 0:
                chi2 += (obs - exp) ** 2 / exp
    df = (len(rows_k) - 1) * (len(cols_k) - 1)
    return chi2, df

def p_approx(chi2, df):
    """Very rough p-value from chi2 using incomplete gamma approx."""
    # Use scipy if available, else report chi2+df only
    try:
        from scipy.stats import chi2 as chi2_dist
        return chi2_dist.sf(chi2, df)
    except ImportError:
        return None

# --- 1a AI type × Application ---
ai_types = ['LLM', 'Transformer', 'NLP']
apps = sorted(set(r['application'] for r in rows if r['application']))

obs_ai_app = defaultdict(int)
for r in rows:
    if r['ai_type'] in ai_types and r['application']:
        obs_ai_app[(r['ai_type'], r['application'])] += 1

chi2_ai_app, df_ai_app = chi_square(obs_ai_app)
p_ai_app = p_approx(chi2_ai_app, df_ai_app)

print("=" * 60)
print("1. Chi-square: AI type × Application")
print("=" * 60)
print(f"  chi2 = {chi2_ai_app:.3f}, df = {df_ai_app}, p = {p_ai_app:.2e}" if p_ai_app else f"  chi2 = {chi2_ai_app:.3f}, df = {df_ai_app}")
if p_ai_app:
    print(f"  → {'Significant (p<0.05)' if p_ai_app < 0.05 else 'Not significant'}")

# Contingency table
print("\n  Contingency (rows=AI type, cols=application):")
header = f"  {'':12s}" + "".join(f"{a:12s}" for a in apps)
print(header)
for ai in ai_types:
    row_vals = [obs_ai_app.get((ai, a), 0) for a in apps]
    row_tot = sum(row_vals)
    print(f"  {ai:12s}" + "".join(f"{v:12d}" for v in row_vals) + f"  | {row_tot}")

# --- 1b AI type × Era ---
eras = ['Pre-2022', 'Post-2022']
obs_ai_era = defaultdict(int)
for r in rows:
    if r['ai_type'] in ai_types and r['era']:
        obs_ai_era[(r['ai_type'], r['era'])] += 1

chi2_ai_era, df_ai_era = chi_square(obs_ai_era)
p_ai_era = p_approx(chi2_ai_era, df_ai_era)

print("\n" + "=" * 60)
print("2. Chi-square: AI type × Era (Pre/Post-2022)")
print("=" * 60)
print(f"  chi2 = {chi2_ai_era:.3f}, df = {df_ai_era}, p = {p_ai_era:.2e}" if p_ai_era else f"  chi2 = {chi2_ai_era:.3f}, df = {df_ai_era}")
if p_ai_era:
    print(f"  → {'Significant (p<0.05)' if p_ai_era < 0.05 else 'Not significant'}")

for ai in ai_types:
    pre  = obs_ai_era.get((ai, 'Pre-2022'), 0)
    post = obs_ai_era.get((ai, 'Post-2022'), 0)
    tot  = pre + post
    print(f"  {ai:12s}: Pre={pre:4d} ({pre/tot*100:.1f}%)  Post={post:4d} ({post/tot*100:.1f}%)")

# ═══════════════════════════════════════════════════════════════════════════
# 3. Mann-Kendall trend test on annual counts 2015-2025
# ═══════════════════════════════════════════════════════════════════════════
year_counts = Counter(r['year'] for r in rows if r['year'])
years = sorted(year_counts.keys())
counts = [year_counts[y] for y in years]

n = len(counts)
S = 0
for i in range(n - 1):
    for j in range(i + 1, n):
        diff = counts[j] - counts[i]
        S += (1 if diff > 0 else -1 if diff < 0 else 0)

var_S = n * (n - 1) * (2 * n + 5) / 18
z_mk = (S - 1) / math.sqrt(var_S) if S > 0 else (S + 1) / math.sqrt(var_S) if S < 0 else 0

# p-value from standard normal
try:
    from scipy.stats import norm
    p_mk = 2 * (1 - norm.cdf(abs(z_mk)))
except ImportError:
    p_mk = None

print("\n" + "=" * 60)
print("3. Mann-Kendall trend test: annual publication count 2015-2025")
print("=" * 60)
print(f"  S = {S}, z = {z_mk:.3f}" + (f", p = {p_mk:.2e}" if p_mk else ""))
if p_mk:
    print(f"  → {'Significant upward trend (p<0.05)' if p_mk < 0.05 and S > 0 else 'Not significant'}")
for y, c in zip(years, counts):
    print(f"    {y}: {c:4d}  {'█' * (c // 10)}")

# ═══════════════════════════════════════════════════════════════════════════
# 4. Fisher exact: LLM in decision-support pre vs post-2022
# ═══════════════════════════════════════════════════════════════════════════
try:
    from scipy.stats import fisher_exact

    pre_llm_dec  = sum(1 for r in rows if r['era']=='Pre-2022'  and r['ai_type']=='LLM' and r['application']=='decision')
    pre_llm_ndec = sum(1 for r in rows if r['era']=='Pre-2022'  and r['ai_type']=='LLM' and r['application']!='decision')
    post_llm_dec = sum(1 for r in rows if r['era']=='Post-2022' and r['ai_type']=='LLM' and r['application']=='decision')
    post_llm_ndec= sum(1 for r in rows if r['era']=='Post-2022' and r['ai_type']=='LLM' and r['application']!='decision')

    table = [[pre_llm_dec, pre_llm_ndec], [post_llm_dec, post_llm_ndec]]
    odds_ratio, p_fisher = fisher_exact(table, alternative='less')

    print("\n" + "=" * 60)
    print("4. Fisher exact: LLM decision-support share Pre vs Post-2022")
    print("=" * 60)
    print(f"  Pre-2022:  decision={pre_llm_dec}, other={pre_llm_ndec}")
    print(f"  Post-2022: decision={post_llm_dec}, other={post_llm_ndec}")
    print(f"  OR = {odds_ratio:.3f}, p = {p_fisher:.4f}")
    print(f"  → {'Significant increase post-2022 (p<0.05)' if p_fisher < 0.05 else 'Not significant'}")
except ImportError:
    print("\n4. Fisher exact: scipy not available")

# ═══════════════════════════════════════════════════════════════════════════
# 5. Silhouette score for k=4 KMeans on TF-IDF of abstracts
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "=" * 60)
print("5. Silhouette score for k=4 KMeans clustering")
print("=" * 60)
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import KMeans
    from sklearn.metrics import silhouette_score
    import numpy as np

    texts = [r.get('text') or (r.get('title','') + ' ' + r.get('abstract','')) for r in rows]
    vectorizer = TfidfVectorizer(max_features=2000, stop_words='english', min_df=3)
    X = vectorizer.fit_transform(texts)

    results = {}
    for k in [3, 4, 5]:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X)
        sil = silhouette_score(X, labels, sample_size=500, random_state=42)
        results[k] = sil
        print(f"  k={k}: silhouette = {sil:.4f}")

    best_k = max(results, key=results.get)
    print(f"\n  Best k by silhouette: k={best_k} (score={results[best_k]:.4f})")
    if best_k == 4:
        print("  ✓ k=4 confirmed as optimal by silhouette score")
    else:
        print(f"  Note: silhouette favors k={best_k} over k=4 (diff = {results[best_k]-results[4]:.4f})")

    sil_k4 = results[4]
except ImportError as e:
    print(f"  sklearn not available: {e}")
    sil_k4 = None

# ═══════════════════════════════════════════════════════════════════════════
# Summary for LaTeX
# ═══════════════════════════════════════════════════════════════════════════
print("\n" + "═" * 60)
print("ANGKA UNTUK LATEX:")
print("═" * 60)
print(f"Chi2 AI×App   : chi2={chi2_ai_app:.2f}, df={df_ai_app}, p={p_ai_app:.2e}")
print(f"Chi2 AI×Era   : chi2={chi2_ai_era:.2f}, df={df_ai_era}, p={p_ai_era:.2e}")
print(f"Mann-Kendall  : S={S}, z={z_mk:.2f}, p={p_mk:.2e}" if p_mk else f"Mann-Kendall  : S={S}, z={z_mk:.2f}")
if sil_k4:
    print(f"Silhouette k=4: {sil_k4:.4f}")
