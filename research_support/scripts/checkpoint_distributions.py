"""Documentation-only plots from archived legacy histogram checkpoints."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PIN = "175e276fcbc0aeb38c3dcd740acb1b6d8aebb3a7"
BANDS = [600, 1000, 1400, 1800, 2200, 2400]


def read_counts(root):
    """Verify compressed histogram and count files before aggregating."""
    complete = json.loads((root / "complete.json").read_text())
    parts = sorted(root.glob("part-*"))
    if len(parts) != complete["parts"] or not parts:
        raise ValueError("Missing checkpoint parts")
    hist = defaultdict(Counter)
    expected = 0
    end = 0
    for i, part in enumerate(parts):
        manifest = json.loads((part / "manifest.json").read_text())
        if manifest["index"] != i or manifest["start"] != end:
            raise ValueError(f"Noncontiguous checkpoint: {part}")
        end = manifest["end"]
        for name in ("hist.csv.gz", "counts.csv.gz"):
            digest = hashlib.sha256((part / name).read_bytes()).hexdigest()
            if digest != manifest["files"][name]:
                raise ValueError(f"Checksum mismatch: {part / name}")
        with gzip.open(part / "counts.csv.gz", "rt") as f:
            counts = {r["stage"]: int(r["count"]) for r in csv.DictReader(f)}
        if counts["all"] != end - manifest["start"]:
            raise ValueError(f"Raw count mismatch: {part}")
        expected += counts["gap_lt_400"]
        with gzip.open(part / "hist.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                if r["termination"] != "board" or r["result"] not in ("1-0", "0-1"):
                    continue
                band = int(r["rating"]) // 200 * 200
                plies, count, gap = int(r["plies"]), int(r["count"]), int(r["gap"])
                if plies < 0 or count <= 0:
                    raise ValueError("Invalid histogram row")
                hist["all", band][plies] += count
                if int(r["equal"]) == 1:
                    hist["near_equal", band][plies] += count
                # Coarse signed gap bins entirely inside [-200,-50) or [50,200).
                # No color correction, matching, or inferred individual raw gap.
                if -200 <= gap < -50 or 50 <= gap < 200:
                    favorite = (gap > 0) == (r["result"] == "1-0")
                    hist["favorite" if favorite else "upset", band][plies] += count
    if end != complete["total"]:
        raise ValueError("Raw archive total mismatch")
    measured = sum(sum(v.values()) for (cohort, _), v in hist.items() if cohort == "all")
    if measured != expected:
        raise ValueError(f"Decisive board count mismatch: {measured} != {expected}")
    return hist, complete, measured


def distribution(counter):
    x = np.array(sorted(counter), dtype=float)
    count = np.array([counter[int(v)] for v in x], dtype=np.int64)
    n = int(count.sum())
    p = count / n
    mean = float(x @ p)
    sd = float(np.sqrt((x - mean)**2 @ p))
    return x, count, p, mean, sd


def save(fig, out, name):
    for extension in ("png", "svg"):
        fig.savefig(out / f"{name}.{extension}", dpi=180, bbox_inches="tight")
    plt.close(fig)


def make_plots(hist, out, minimum):
    # Keep exact counts and denominators for all available bands, even omitted ones.
    with (out / "duration_counts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cohort", "band_lower", "band_upper", "plies", "count"])
        for (cohort, band), counter in sorted(hist.items()):
            for plies, count in sorted(counter.items()):
                w.writerow([cohort, band, band + 200, plies, count])
    with (out / "duration_summary.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cohort", "band_lower", "n", "mean_plies", "sd_plies", "zero_ply_count"])
        for (cohort, band), counter in sorted(hist.items()):
            _, count, _, mu, sd = distribution(counter)
            w.writerow([cohort, band, int(count.sum()), mu, sd, counter.get(0, 0)])

    def eligible(cohort, bands):
        return [(b, distribution(hist[cohort, b])) for b in bands
                if (cohort, b) in hist and sum(hist[cohort, b].values()) >= minimum]

    near = eligible("near_equal", BANDS)
    if not near:
        raise ValueError("No selected near-equal bands meet support minimum")
    fig, ax = plt.subplots(figsize=(9, 5))
    for b, (x, _, p, _, _) in near:
        ax.plot(x, p, label=f"{b}–{b+200}")
    ax.set(xlabel="Duration (plies)", ylabel="Probability mass per ply",
           title="Near-equal-strength 3+0 decisive board games")
    ax.legend(title="Mean Elo band")
    save(fig, out, "duration_pmf")

    fig, ax = plt.subplots(figsize=(9, 5))
    for b, (x, _, p, mu, sd) in near:
        if sd > 0:
            ax.step((x-mu)/sd, np.cumsum(p), where="post", label=f"{b}–{b+200}")
    ax.set(xlabel="Standardized duration (T − mean) / SD", ylabel="Empirical CDF",
           title="Distribution-collapse diagnostic (not a formal test)")
    ax.legend(title="Mean Elo band")
    save(fig, out, "standardized_cdf")

    fig, ax = plt.subplots(figsize=(9, 5))
    for b, (x, _, p, _, _) in near:
        survival = np.cumsum(p[::-1])[::-1]
        ax.step(x, survival, where="pre", label=f"{b}–{b+200}")
    ax.set(xlabel="Duration (plies)", ylabel="P(T ≥ t)", yscale="log",
           title="Near-equal-strength empirical survival tails")
    ax.legend(title="Mean Elo band")
    save(fig, out, "duration_survival")

    all_bands = sorted(b for cohort, b in hist if cohort == "near_equal")
    heat = eligible("near_equal", all_bands)
    if heat:
        # Retain the full tail in the last 10-ply bucket, not discarded mass.
        # Columns 0..19 are [0,10), ... [190,200); column 20 is 200+.
        matrix = np.full((len(all_bands), 21), np.nan)
        for b, (x, _, p, _, _) in heat:
            indices = np.minimum(x.astype(int)//10, 20)
            matrix[all_bands.index(b)] = np.bincount(indices, weights=p, minlength=21)
        fig, ax = plt.subplots(figsize=(11, 6))
        image = ax.imshow(np.ma.masked_invalid(matrix), aspect="auto", origin="lower")
        ax.set_yticks(range(len(all_bands)), [str(b+100) for b in all_bands])
        ax.set_xticks([0, 5, 10, 15, 20], ["0–9", "50–59", "100–109", "150–159", "200+"])
        ax.set(xlabel="Duration bin (plies)", ylabel="Mean Elo band center",
               title="Near-equal duration probability by rating (row normalized)")
        fig.colorbar(image, ax=ax, label="Probability mass")
        save(fig, out, "duration_rating_heatmap")

    fig, axs = plt.subplots(2, 3, figsize=(13, 7), sharex=True, sharey=True)
    for b, ax in zip(BANDS, axs.flat):
        ax.set_title(f"{b}–{b+200} Elo")
        pair = [eligible(cohort, [b]) for cohort in ("favorite", "upset")]
        if not all(pair):
            ax.text(.5, .5, "Insufficient support", transform=ax.transAxes, ha="center")
            continue
        for cohort, rows in zip(("favorite", "upset"), pair):
            _, (x, count, p, _, _) = rows[0]
            ax.plot(x, p, label=f"{cohort}: N={count.sum():,}")
        ax.legend(fontsize=8)
    fig.supxlabel("Duration (plies)")
    fig.supylabel("Conditional probability mass")
    fig.suptitle("Raw favorite and upset duration distributions (unmatched gap bins)")
    save(fig, out, "favorite_upset_pmf")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkpoint_dir", type=Path)
    p.add_argument("output_dir", type=Path)
    p.add_argument("--min-count", type=int, default=2400)
    p.add_argument("--source-commit", default=PIN)
    args = p.parse_args()
    if args.min_count < 1:
        p.error("--min-count must be positive")
    if args.output_dir.exists():
        p.error("Output directory already exists; choose a new versioned directory")
    hist, complete, measured = read_counts(args.checkpoint_dir)
    args.output_dir.mkdir(parents=True)
    make_plots(hist, args.output_dir, args.min_count)
    (args.output_dir / "provenance.json").write_text(json.dumps({
        "source_commit_declared": args.source_commit,
        "checkpoint_complete": complete,
        "verified_legacy_board_decisive_count": measured,
        "minimum_plot_group_count": args.min_count,
        "unit": "plies",
        "near_equal_definition": "abs(raw Elo gap) < 50",
        "favorite_upset_definition": "raw rating favorite; bins [-200,-50) and [50,200), no matching",
        "status": "descriptive discovery visualization; not external validation"
    }, indent=2) + "\n")
    print(f"Completed visualization from {measured:,} decisive board games")


if __name__ == "__main__":
    main()
