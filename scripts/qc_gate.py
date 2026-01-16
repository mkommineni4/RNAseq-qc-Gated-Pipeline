
import argparse
from pathlib import Path
import pandas as pd


def parse_star_log_final(log_path: Path) -> dict:
    metrics = {
        "uniquely_mapped_pct": None,
        "multi_mapped_pct": None,
    }

    if not log_path.exists():
        return metrics

    for line in log_path.read_text(errors="ignore").splitlines():
        if "Uniquely mapped reads %" in line:
            metrics["uniquely_mapped_pct"] = float(
                line.split("|")[1].strip().replace("%", "")
            )
        elif "% of reads mapped to multiple loci" in line:
            metrics["multi_mapped_pct"] = float(
                line.split("|")[1].strip().replace("%", "")
            )

    return metrics


def qc_decision(metrics: dict):
    reasons = []

    um = metrics.get("uniquely_mapped_pct")
    mm = metrics.get("multi_mapped_pct")

    if um is None:
        reasons.append("Missing STAR Log.final.out")
    else:
        if um < 60.0:
            reasons.append(f"Low uniquely mapped reads: {um:.1f}% (< 60%)")

    if mm is not None and mm > 20.0:
        reasons.append(f"High multi-mapped reads: {mm:.1f}% (> 20%)")

    status = "PASS" if not reasons else "FAIL"
    return status, reasons


def main():
    parser = argparse.ArgumentParser(description="QC gate for RNA-seq samples")
    parser.add_argument("--star_dir", required=True)
    parser.add_argument("--out_csv", required=True)
    args = parser.parse_args()

    star_dir = Path(args.star_dir)
    rows = []

    for sample_dir in sorted(p for p in star_dir.iterdir() if p.is_dir()):
        sample = sample_dir.name
        log_final = sample_dir / "Log.final.out"

        metrics = parse_star_log_final(log_final)
        status, reasons = qc_decision(metrics)

        rows.append({
            "sample": sample,
            "status": status,
            "reasons": "; ".join(reasons),
            **metrics
        })

    df = pd.DataFrame(rows)
    df.to_csv(args.out_csv, index=False)

    print(df[["sample", "status", "reasons"]].to_string(index=False))


if __name__ == "__main__":
    main()

