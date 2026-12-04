# Stage 9 — Method Taxonomy

Organizes methods into families. For each family, the synthesis records: **main assumption · typical
datasets · strengths · weaknesses · leakage sensitivity · evidence strength · reproducibility**. The
per-family evidence table is populated from `../03_extraction/extraction_master.csv` (do not fill
performance numbers here until extracted and verified).

## 1. Traditional ML
- Handcrafted features (PSD, DE, DASM/RASM/DCAU, entropy, connectivity) + **SVM / KNN / RF / LDA / LR / ELM**.
- **Riemannian geometry** methods (covariance features on the SPD manifold; tangent-space mapping).
- **Feature selection / source selection** (channel selection, subject/source weighting).

## 2. Deep learning
- **CNN** (spatial/spectral maps, topographic inputs).
- **RNN / LSTM / GRU** (temporal dynamics).
- **CNN–RNN hybrids**.
- **Attention models** and **Transformers** (self-attention over channels/time/bands).
- **GNNs** (electrodes as graph nodes; functional connectivity edges).
- **Autoencoders** (representation learning / denoising).

## 3. Transfer / domain adaptation
- **Shallow alignment:** TCA / JDA / BDA, **CORAL**, **MMD**-based alignment.
- **Adversarial:** DANN, CDAN, ADDA, MCD.
- **Optimal transport** alignment.
- **Riemannian alignment** (e.g., recentering covariance distributions).
- **Prototype alignment**.
- **Source selection / source weighting / subject clustering**.
- **Source-free adaptation (SFDA)**.
- **Test-time adaptation (TTA)**.

## 4. Self-supervised / foundation approaches
- **Contrastive learning** (e.g., subject-invariant representations).
- **Masked EEG modeling**.
- **Cross-dataset pretraining**.
- **Prompt / adapter methods** (if present in the literature).

## Per-family report template (one block per family)

```
### <Family name>
- Main assumption:
- Typical datasets:
- Strengths:
- Weaknesses:
- Leakage sensitivity:        (which leakage types this family is most prone to)
- Evidence strength:          (strong / moderate / weak / insufficient — based on # leakage-safe studies)
- Reproducibility:            (code availability + result reproducibility observed)
- Representative studies:     (paper_id list — verified only)
```

> Leakage-sensitivity note: transductive UDA (protocol I) and methods that fit normalization/feature
> selection across all data are structurally more exposed to inflated cross-subject claims; this is
> assessed per study, not assumed for a whole family.
