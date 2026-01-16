

# QC-Gated RNA-seq Analysis Pipeline

This repository contains an **industry-oriented RNA-seq analysis pipeline** that emphasizes **data quality enforcement, reproducibility, and defensible decision-making**.

Unlike tutorial-style pipelines, this workflow explicitly **accepts or rejects samples** based on alignment and sequencing quality metrics before downstream quantification.

---

## Key Features

- End-to-end RNA-seq processing from raw FASTQ files
- Alignment using **STAR**
- Quality control using **FASTQC** and **MultiQC**
- Explicit **QC gating logic (PASS / FAIL)** with documented reasons
- Gene-level quantification using **featureCounts**
- Downstream analysis performed **only on QC-approved samples**

---

## Pipeline Overview

1. Raw read quality assessment (FASTQC)
2. Reference genome indexing (STAR)
3. Read alignment (STAR)
4. Aggregated QC reporting (MultiQC)
5. QC-based sample acceptance or rejection
6. Gene-level quantification for PASS samples only

---

## Quality Control Criteria

Samples are evaluated using STAR alignment metrics:

- Uniquely mapped reads ≥ configurable threshold
- Multi-mapped reads ≤ configurable threshold

Samples failing QC are excluded from quantification, and reasons are recorded in a summary report.

---

## Project Structure

rnaseq-qc-gated/
├── data/
│ ├── raw/ # raw FASTQ files (not committed)
│ └── ref/ # genome FASTA and GTF
├── scripts/
│ ├── qc_gate.py
│ └── build_counts_matrix.py
├── results/ # pipeline outputs (not committed)
├── run_pipeline.sh
└── environment.yml


---

## Environment Setup

```bash
conda env create -f environment.yml
conda activate rnaseq-qc-gated
