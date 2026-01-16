import argparse
import subprocess
from pathlib import Path
import pandas as pd

def run_featurecounts(bams, gtf, out_txt, threads):
    cmd = [
        "featureCounts",
        "-T", str(threads),
        "-a", str(gtf),
        "-o", str(out_txt),
        "-g", "gene_id",
        "-t", "exon",
    ] + [str(b) for b in bams]
    subprocess.run(cmd, check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--star_dir", required=True)
    ap.add_argument("--gtf", required=True)
    ap.add_argument("--qc_csv", required=True)
    ap.add_argument("--out_dir", required=True)
    ap.add_argument("--threads", type=int, default=4)
    args = ap.parse_args()

    star_dir = Path(args.star_dir)
    gtf = Path(args.gtf)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    qc = pd.read_csv(args.qc_csv)
    pass_samples = qc.loc[qc["status"] == "PASS", "sample"].tolist()
    if not pass_samples:
        raise SystemExit("No PASS samples. Adjust thresholds or verify data.")

    bams = []
    for s in pass_samples:
        bam = star_dir / s / "Aligned.sortedByCoord.out.bam"
        if not bam.exists():
            raise FileNotFoundError(f"Missing BAM for {s}: {bam}")
        bams.append(bam)

    out_txt = out_dir / "featurecounts.txt"
    run_featurecounts(bams, gtf, out_txt, args.threads)

    df = pd.read_csv(out_txt, sep="\t", comment="#")
    mat = df[["Geneid"] + df.columns.tolist()[6:]].copy()

    rename = {"Geneid": "gene_id"}
    for col in mat.columns[1:]:
        rename[col] = Path(col).parent.name  # sample folder name
    mat = mat.rename(columns=rename)

    mat.to_csv(out_dir / "counts_matrix.tsv", sep="\t", index=False)
    print(f"Wrote: {out_dir / 'counts_matrix.tsv'}")
    print("PASS samples:", pass_samples)

if __name__ == "__main__":
    main()
