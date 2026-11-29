"""Command line interface for a labeled multivariate time series."""
import argparse
import csv
import json
from pathlib import Path

import numpy as np

from .method import infer_network, series_array, transfer_scores
from .runtime import IDTXL_COMMIT, JIDT_SHA256


def read_observations(path):
    suffix = path.suffix.lower()
    if suffix not in {".csv", ".tsv"}:
        raise ValueError("Use .csv or .tsv with a variable-name header.")
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = csv.reader(f, delimiter="," if suffix == ".csv" else "\t")
        labels = [label.strip() for label in next(rows, ())]
        if not all(labels) or len(set(labels)) != len(labels):
            raise ValueError("Variable names must be nonempty and unique.")
        values = []
        for line, row in enumerate(rows, 2):
            if len(row) != len(labels):
                raise ValueError(f"Line {line} has an unexpected column count.")
            try:
                values.append([float(v) for v in row])
            except ValueError as exc:
                raise ValueError(f"Line {line} contains a missing or nonnumeric value.") from exc
    return labels, series_array(values)


def read_edges(path, labels):
    idx = {label: i for i, label in enumerate(labels)}
    with path.open(newline="", encoding="utf-8-sig") as f:
        rows = csv.reader(f, delimiter="\t")
        if next(rows, []) != ["source", "target"]:
            raise ValueError("Edge TSV must have the two-column header source, target.")
        edges = set()
        for number, row in enumerate(rows, 2):
            if len(row) != 2 or any(v not in idx for v in row):
                raise ValueError(f"Missing or unknown endpoint at edge-file line {number}.")
            edges.add((idx[row[0]], idx[row[1]]))
    return tuple(sorted(edges))


def put_tsv(path, header, rows):
    with path.open("x", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("observations", type=Path)
    parser.add_argument("output", type=Path, help="New output directory")
    parser.add_argument("--seed", type=int, default=123)
    parser.add_argument("--alphabet-size", type=int, help="Use the paper's discrete profile")
    graph = parser.add_mutually_exclusive_group()
    graph.add_argument("--edges", type=Path, help="Score a supplied directed edge TSV")
    graph.add_argument("--unpruned", action="store_true", help="Score all other variables")
    args = parser.parse_args()

    if args.output.exists():
        parser.error("Output directory already exists; choose a new directory.")
    if not 0 <= args.seed < 2**32:
        parser.error("Seed must be in [0, 2**32).")
    try:
        labels, values = read_observations(args.observations)
        alphabet = args.alphabet_size
        if alphabet is not None and (alphabet < 2 or (values < 0).any()
                                     or (values >= alphabet).any()
                                     or not np.equal(values, np.floor(values)).all()):
            raise ValueError("Discrete data must contain integer states in [0, alphabet_size).")
        nonfinite = None
        if args.edges:
            edges = read_edges(args.edges, labels)
            mode = "supplied"
        elif args.unpruned:
            edges = tuple((i, j) for i in range(len(labels)) for j in range(len(labels)) if i != j)
            mode = "unpruned"
        else:
            inference = infer_network(values, seed=args.seed, alphabet_size=alphabet)
            edges = inference.edges
            nonfinite = inference.nonfinite_selected_cte
            mode = "inferred"
        values_of_te = transfer_scores(values, edges, discrete_kernel=alphabet is not None)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))

    args.output.mkdir(parents=True)
    put_tsv(args.output / "edges.tsv", ("source", "target"),
            ((labels[i], labels[j]) for i, j in edges))
    put_tsv(args.output / "scores.tsv", ("node", "outte_bits", "inte_bits"),
            ((name, *values_of_te[i]) for i, name in enumerate(labels)))
    (args.output / "run.json").write_text(json.dumps({
        "idtxl_tag": "v1.6.0", "idtxl_commit": IDTXL_COMMIT, "jidt_sha256": JIDT_SHA256,
        "observations": int(values.shape[0]), "nodes": len(labels), "graph": mode,
        "edges": len(edges), "seed": args.seed if mode == "inferred" else None,
        "lag": 1, "alphabet_size": alphabet, "nonfinite_selected_cte": nonfinite,
    }, indent=2)+"\n")
    if nonfinite:
        print(f"Warning: IDTxl selected {nonfinite} links with nonfinite CTE. See the limitations in README.md.")
    print(f"Saved {len(labels)} node scores and {len(edges)} edges.")
