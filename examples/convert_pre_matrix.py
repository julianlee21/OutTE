"""Convert a lawfully obtained PRE-style variable-row matrix to observation-row TSV."""
import argparse
import csv
from pathlib import Path
import numpy as np


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix", type=Path, help="First row is the ordered sample-time header.")
    parser.add_argument("output", type=Path)
    parser.add_argument("--labels", type=Path, help="Optional plain text, one label per variable row.")
    args = parser.parse_args()
    matrix = np.loadtxt(args.matrix, dtype=np.int64, skiprows=1, ndmin=2)
    labels = args.labels.read_text(encoding="utf-8").splitlines() if args.labels else [
        f"variable_{i+1}" for i in range(matrix.shape[0])
    ]
    if len(labels) != matrix.shape[0] or len(set(labels)) != len(labels) or not all(s.strip() for s in labels):
        parser.error("Provide a unique, nonempty label for each variable row.")
    with args.output.open("x", newline="",encoding="utf-8") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(labels)
        writer.writerows(matrix.T)


if __name__=="__main__":
    main()
