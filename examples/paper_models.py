"""Generate and optionally sweep the SR and ISXR models of Lee (2025)."""
import argparse
import csv
from pathlib import Path
import random


DEFAULT_LENGTHS = {"sr": 300, "isxr": 1000}


def generate(model, length, extras):
    if model not in DEFAULT_LENGTHS or length < 2 or extras < 0:
        raise ValueError("Choose sr or isxr, at least two observations and nonnegative extras.")
    rng = random.Random(123)
    driver = [rng.randrange(2 if model == "sr" else 4) for _ in range(length)]
    channels = []
    for bit in range(1 if model == "sr" else 2):
        receiver = [rng.randrange(2)]
        for state in driver[:-1]:
            receiver.append(receiver[-1] ^ ((state >> bit) & 1))
        channels.append(receiver)
    upstream = [] if model == "sr" else [[rng.randrange(2) for _ in range(length)]]
    independent = [[rng.randrange(2) for _ in range(length)] for _ in range(extras)]
    if upstream:
        bits = [rng.randrange(2)]
        for t in range(1, length):
            bits.append(bits[-1] ^ upstream[0][t-1])
        channels[0] = [2*high + low for high, low in zip(channels[0], bits)]
    labels = (["S", "R"] if model == "sr" else ["I", "X", "R", "S"])
    labels += [f"C{i+1}" for i in range(extras)]
    return labels, list(zip(driver, *channels, *upstream, *independent))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", choices=DEFAULT_LENGTHS)
    p.add_argument("output", type=Path, help="A new output directory")
    p.add_argument("--confounders", type=int, default=0,
                   help="Number of additional independent chains; published sweeps use 0, 3, 6.")
    p.add_argument("--sweep", action="store_true", help="Calculate each sample prefix")
    p.add_argument("--first-prefix", type=int, default=2)
    args = p.parse_args()
    length = DEFAULT_LENGTHS[args.model]
    parser_minimum = args.first_prefix if args.sweep else length
    if not 2 <= parser_minimum <= length or args.confounders < 0:
        p.error("Invalid prefix or confounder count.")

    labels, rows = generate(args.model, length, args.confounders)
    args.output.mkdir(parents=True)
    with (args.output / "observations.csv").open("x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(labels)
        writer.writerows(rows)
    if not args.sweep:
        return
    import numpy as np
    from outte_pre import infer_network, transfer_scores

    alphabet = 2 if args.model == "sr" else 4
    complete = [(i,j) for i in range(len(labels)) for j in range(len(labels)) if i != j]
    values = np.array(rows, dtype=np.int64)
    output_names = ["observations"] + [f"{mode}_{name}_{score}_bits"
                                    for mode in ("pruned","unpruned") for name in labels
                                    for score in ("outte","inte")]
    with (args.output/"prefix-scores.tsv").open("x", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(output_names)
        for n in range(args.first_prefix, length+1):
            x = values[:n]
            edges = infer_network(x, seed=n, alphabet_size=alphabet).edges
            pruned = transfer_scores(x, edges, discrete_kernel=True)
            unpruned = transfer_scores(x, complete, discrete_kernel=True)
            writer.writerow((n, *pruned.ravel(), *unpruned.ravel()))


if __name__ == "__main__":
    main()
