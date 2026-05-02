# Replication Package: A Multi-Layer Perspective on the Paradigm Shift in Maintenance AI

> Systematic Literature Review (SLR) of 757 peer-reviewed studies on AI (Transformer, LLM, NLP) applied to industrial equipment maintenance, 2015–2025.

---

## 📄 Paper

**Title:** A Multi-Layer Perspective on the Paradigm Shift in Maintenance AI: A Systematic Literature Review  
**Databases:** Scopus, IEEE Xplore, ScienceDirect  
**Protocol:** PRISMA 2020  
**Period:** 2015–2025  
**Corpus:** 757 included studies

---

## 📁 Repository Structure

```
maintenance-ai/
├── README.md
├── data/
│   ├── SLR_ANALYZED_DATASET.csv     # 757 papers: title, abstract, year, ai_type, application, domain, era
│   ├── SLR_FINAL_DATASET.csv        # Raw merged dataset before labeling
│   └── quality_scores_v2.csv        # 757 papers with 7-criterion quality scores (Q1–Q7)
├── scripts/
│   ├── assign_labels.py             # Keyword-based AI-type classification (LLM / Transformer / NLP)
│   ├── statistical_tests.py         # Chi-square (AI×App, AI×Era), Mann-Kendall, Silhouette
│   ├── interrater_kappa.py          # Cohen's Kappa computation (100-paper stratified sample)
│   ├── quality_v2.py                # 7-criterion quality rubric scoring
│   └── spot_check.py                # 25-paper borderline annotation & agreement
└── supplementary/
    └── spot_check_sample.csv        # 25 borderline papers with automated and manual labels
```

---

## 📊 Dataset Columns

### `SLR_ANALYZED_DATASET.csv`

| Column | Description |
|--------|-------------|
| `title` | Paper title |
| `abstract` | Paper abstract |
| `year` | Publication year |
| `title_norm` | Lowercased/normalized title |
| `text` | Concatenated title + abstract (used for classification) |
| `era` | `Pre-2022` or `Post-2022` |
| `ai_type` | `LLM`, `Transformer`, or `NLP` |
| `application` | `Fault Detection`, `Prediction`, `Diagnosis`, `Anomaly Detection`, `Decision Support`, `Text Summarization`, `Other` |
| `domain` | e.g., `Energy`, `Manufacturing`, `Aviation`, `Transportation`, etc. |

### `quality_scores_v2.csv`

| Column | Description |
|--------|-------------|
| `Q1`–`Q7` | Binary criterion scores (0 or 1) |
| `total` | Sum of Q1–Q7 |
| `grade` | `High` (≥5), `Medium` (3–4), `Low` (≤2) |

---

## ▶️ How to Reproduce

### Requirements

```bash
pip install scipy scikit-learn numpy pandas
```

Python 3.8+ required.

### 1. Reproduce classification labels

```bash
python scripts/assign_labels.py
```

Assigns `ai_type` (LLM / Transformer / NLP) to each paper using keyword matching on title + abstract.

### 2. Reproduce all statistical tests

```bash
python scripts/statistical_tests.py
```

Outputs:
- **Chi-square AI × Application** (3×7): χ²=40.44, df=12, p<0.001, Cramér's V=0.163
- **Chi-square AI × Era** (3×2): χ²=68.88, df=2, p<0.001, Cramér's V=0.302
- **Mann-Kendall trend test**: S=59, z=3.98, p<0.001
- **Silhouette scores**: k=3→0.014, k=4→0.018, k=5→0.022

### 3. Reproduce Cohen's Kappa (inter-rater reliability)

```bash
python scripts/interrater_kappa.py
```

Outputs:
- 100-paper stratified sample (34 LLM, 34 Transformer, 32 NLP)
- Observed agreement: 75% (75/100)
- Cohen's Kappa: κ=0.627 [Substantial agreement]

### 4. Reproduce quality assessment

```bash
python scripts/quality_v2.py
```

Outputs:
- Q1–Q7 pass rates
- High (14.0%) / Medium (57.2%) / Low (28.8%) distribution
- Quality breakdown by AI type

### 5. Reproduce spot-check annotation

```bash
python scripts/spot_check.py
```

Outputs agreement on 25 purposively sampled borderline papers (worst-case estimate: 56%).

---

## 📈 Key Results (for quick reference)

| Metric | Value |
|--------|-------|
| Total included papers | 757 |
| Transformer share | 60.6% |
| LLM share | 28.8% |
| NLP share | 10.6% |
| Papers published post-2022 | 81.5% |
| Mann-Kendall z | 3.98 (p<0.001) |
| Chi² AI×App | 40.44 (p<0.001, V=0.163) |
| Chi² AI×Era | 68.88 (p<0.001, V=0.302) |
| Cohen's Kappa | 0.627 [Substantial] |
| High quality papers | 14.0% (106/757) |

---

## 📬 Contact

For questions regarding the dataset or scripts, please open an issue or contact the corresponding author.
