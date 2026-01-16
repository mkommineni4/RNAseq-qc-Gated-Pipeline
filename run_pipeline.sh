#!/usr/bin/env bash
set -euo pipefail

THREADS=4

RAW_DIR="data/raw"
REF_FA="data/ref/genome.fa"
REF_GTF="data/ref/genes.gtf"
STAR_INDEX="data/ref/star_index"

OUT_FASTQC="results/fastqc"
OUT_MULTI="results/multiqc"
OUT_STAR="results/star"
OUT_COUNTS="results/counts"
OUT_REPORTS="results/reports"

mkdir -p "$OUT_FASTQC" "$OUT_MULTI" "$OUT_STAR" "$OUT_COUNTS" "$OUT_REPORTS"

echo "== FASTQC =="
fastqc -t "$THREADS" -o "$OUT_FASTQC" "$RAW_DIR"/*.fastq* 2>/dev/null || true

echo "== Build STAR index (first run only) =="
if [ ! -d "$STAR_INDEX" ] || [ -z "$(ls -A "$STAR_INDEX" 2>/dev/null)" ]; then
  mkdir -p "$STAR_INDEX"
  STAR --runThreadN "$THREADS" \
       --runMode genomeGenerate \
       --genomeDir "$STAR_INDEX" \
       --genomeFastaFiles "$REF_FA" \
       --sjdbGTFfile "$REF_GTF" \
       --sjdbOverhang 99
fi

echo "== Align each sample with STAR =="
for R1 in "$RAW_DIR"/*_1.fastq.gz "$RAW_DIR"/*_1.fastq "$RAW_DIR"/*_1.fq.gz "$RAW_DIR"/*_1.fq; do
  [ -e "$R1" ] || continue
  R2="${R1/_1./_2.}"
  if [ ! -f "$R2" ]; then
    echo "Skipping (missing pair): $R1"
    continue
  fi

  SAMPLE="$(basename "$R1")"
  SAMPLE="${SAMPLE%%_1*}"
  SAMPLE_OUT="$OUT_STAR/$SAMPLE"
  mkdir -p "$SAMPLE_OUT"

  READCMD="cat"
  if [[ "$R1" == *.gz ]]; then READCMD="zcat"; fi

  echo "  -> $SAMPLE"
  STAR --runThreadN "$THREADS" \
       --genomeDir "$STAR_INDEX" \
       --readFilesIn "$R1" "$R2" \
       --readFilesCommand "$READCMD" \
       --outFileNamePrefix "$SAMPLE_OUT/" \
       --outSAMtype BAM SortedByCoordinate \
       --outFilterMultimapNmax 20 \
       --outFilterMismatchNoverReadLmax 0.04
done

echo "== MultiQC =="
multiqc -o "$OUT_MULTI" "$OUT_FASTQC" "$OUT_STAR" || true

echo "== QC gating =="
python scripts/qc_gate.py --star_dir "$OUT_STAR" --out_csv "$OUT_REPORTS/qc_decisions.csv"

echo "== featureCounts for PASS samples only =="
python scripts/build_counts_matrix.py \
  --star_dir "$OUT_STAR" \
  --gtf "$REF_GTF" \
  --qc_csv "$OUT_REPORTS/qc_decisions.csv" \
  --out_dir "$OUT_COUNTS" \
  --threads "$THREADS"

echo ""
echo "DONE ✅"
echo "QC decisions: $OUT_REPORTS/qc_decisions.csv"
echo "Counts matrix: $OUT_COUNTS/counts_matrix.tsv"
echo "MultiQC report: $OUT_MULTI/multiqc_report.html"
