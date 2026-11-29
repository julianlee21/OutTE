# OutTE: Outgoing and Incoming Transfer Entropy for Multivariate Time Series

> Julian Lee (2025). “Identifying key drivers in a stochastic dynamical
> system through estimation of transfer entropy between univariate and
> multivariate time series.” *Physical Review E*, **111**(2), 024308.
> [DOI 10.1103/PhysRevE.111.024308](https://doi.org/10.1103/PhysRevE.111.024308).

OutTE is a Python implementation of the method described in the paper above
for identifying key drivers in stochastic dynamical systems from multivariate
time series. Outgoing transfer entropy (OutTE) measures predictive information
transferred from one variable to its selected outgoing neighbors **jointly**,
rather than summing pairwise transfer entropies. Incoming transfer entropy
(InTE) measures transfer from selected incoming neighbors jointly to one variable.

The software accepts CSV or TSV time series, infers a directed network or
uses a supplied network, and computes node-level OutTE and InTE in bits.
It also includes synthetic examples from the paper.

**If you use this software in your research, please cite the paper above.**
Citation metadata is available in [CITATION.cff](CITATION.cff).

## Quick start

On Linux x86-64, first install a recent Conda distribution and make `conda`,
`git`, and `curl` available. Clone the repository and run:

```sh
git clone https://github.com/julianlee21/OutTE.git
cd OutTE
./scripts/bootstrap
./scripts/run examples/paper_models.py sr run-sr
./scripts/run -m outte_pre run-sr/observations.csv run-sr-scores --alphabet-size 2
cat run-sr-scores/edges.tsv
cat run-sr-scores/scores.tsv
```

To run the tests (optional):

```sh
./scripts/run -m unittest discover -s tests -v
```

The bootstrap fetches an isolated CPython 3.11.11 build, installs a pinned
Eclipse Temurin 17 JRE with a SHA-256 check, and installs official IDTxl
v1.6.0 from its pinned GitHub commit. A separate JIDT download is
unnecessary because the installed IDTxl distribution provides the JAR.
The runtime is local to the project by default. Set `OUTTE_RUNTIME_DIR`
to place downloads and the installed environment outside the source tree.

### Example input and output

The bundled SR example generates 300 observations of the binary source
`S` and receiver `R`. The CSV header names the variables. Each subsequent
row is a numeric observation in time order. Here are the first three
observations in `run-sr/observations.csv`.

```csv
S,R
0,1
1,1
0,0
```

Running the commands above on all 300 observations gave the following
tab-separated outputs in `run-sr-scores/`.

**`edges.tsv`**

```tsv
source	target
S	R
```

**`scores.tsv`**

```tsv
node	outte_bits	inte_bits
S	0.9980982750541437	0.0
R	0.0	0.9980982750541437
```

### Manual setup

Use CPython 3.11 and a compatible 64-bit Java runtime (Java 17 recommended).
Point `JAVA_HOME` to that installation if JPype cannot find the JVM.
This route is appropriate on another platform with compatible Python
wheels. A Git client is needed for the pinned source dependency.

```sh
python3.11 -m venv .venv
. .venv/bin/activate
python -m pip install pip==25.0.1 setuptools==75.8.2 wheel==0.45.1
python -m pip install --no-build-isolation -r requirements.txt
python -m pip install --no-build-isolation --no-deps .
python -m pip check
python -m unittest discover -s tests -v
outte-pre --help
```

If using a Python process with a running JVM, the pinned JAR must already be
its active JIDT implementation. Start a fresh Python process if the JVM has
loaded a different JIDT.

## Your own time series

Use UTF-8 CSV or TSV with unique variable names as the header, one variable
per column and one observation per row in chronological order. Include only
finite numeric observations. The lag of one means **one sample interval**.
Align and regularly sample the variables before analysis. Omit time metadata
and handle gaps or missing values before writing the matrix. The software
preserves row order and performs no imputation.

```sh
./scripts/run -m outte_pre observations.tsv run-inferred
./scripts/run -m outte_pre observations.tsv run-known --edges supplied-edges.tsv
./scripts/run -m outte_pre observations.tsv run-unpruned --unpruned
```

If you used the manual setup instead of the bootstrap, run `outte-pre`
in the activated virtual environment in place of `./scripts/run -m outte_pre`.

The default learns the graph by the paper's Gaussian CMI workflow. To score
a supplied graph, use a TSV with exactly two columns headed `source` and
`target` and the same labels as the observation header. For a discrete PRE
simulation, pass `--alphabet-size 2` for states 0 and 1 or `--alphabet-size 4`
for states 0 to 3. The output directory must be new.

| Output | Contents |
|---|---|
| `edges.tsv` | Directed links selected or supplied before scoring |
| `scores.tsv` | One row per variable with `outte_bits` and `inte_bits` |
| `run.json` | Mode, dimensions, inference seed, dependency identity and nonfinite selected CTE count |

A node with an empty outgoing or incoming set receives 0 for that score.
The Python functions `infer_network(data)` and `transfer_scores(data, edges)`
take a time-by-variable array and zero-based directed pairs. The returned
score columns are OutTE and InTE, in that order.

## Method and reproduction

For a source `i` with outgoing set `S_i`, the lag-one estimand is
`I(X_i(t−1); X_S_i(t) | X_S_i(t−1))`. The pipeline first uses
IDTxl's multivariate TE for greedy source selection, minimum-statistic
pruning, omnibus testing and sequential maximum-statistic testing.
The PRE real-data profile uses Gaussian CMI, 200/200/500/500 surrogates
and test alpha 0.05. It uses the uncorrected adjacency as in the PRE
analysis; network-wide FDR is off. The selected graph supplies the
joint variable sets to the JIDT multivariate kernel TE estimator.
The real-data profile uses width 0.5 and JIDT normalization. The PRE
discrete simulation profile uses discrete CMI for inference and width
0.95 without normalization for kernel TE. The lag and history are one.
For `--unpruned`, each node is evaluated against all other nodes jointly.

The published implementation used a local pre-fix IDTxl snapshot. The
current dependency corrects a permutation of significance flags and
p-values during the final sequential maximum-statistic test. That fix can
change the identities of retained sources even when link counts stay the
same. The included regression test checks a case where the old mapping
would keep the wrong source.
[Upstream fix](https://github.com/pwollstadt/IDTxl/commit/194fd0dfd8ae7df0a4c2a8319eead24ef79be54b)

See [reproduction instructions](docs/REPRODUCTION.md) for the SR and ISXR
prefix sweeps, the archival-version distinction, and the original oral
data provenance. No oral samples or derived subject data are distributed.

## Known limitations

- Gaussian CMI uses a covariance model. A weak partial correlation can
  conceal nonlinear conditional dependence. Sparse, tied, non-Gaussian,
  irregularly sampled or autocorrelated data can alter the meaning or
  calibration of the significance tests.
- In the installed JIDT implementation, conditionally singular joint
  covariance can yield infinite CTE. The selected nonfinite count is logged
  and the legacy workflow's edge selection is preserved. Review those
  results before using individual edges as evidence.
- The fixed-width joint kernel estimate can degrade rapidly with outgoing
  or incoming dimension at finite sample size. Underestimation, unstable
  rankings and occasional slightly negative estimates are possible.
- OutTE measures joint predictive information from observational series.
  Its interpretation as a causal or interventional effect depends on
  modeling assumptions and study design.
  [JIDT Gaussian CMI implementation](https://github.com/jlizier/jidt/blob/v1.6.1/java/source/infodynamics/measures/continuous/gaussian/ConditionalMutualInfoCalculatorMultiVariateGaussian.java)

## Dependencies, credits and licensing

- [IDTxl v1.6.0](https://github.com/pwollstadt/IDTxl/tree/v1.6.0) performs
  network inference and statistical testing. IDTxl is distributed under
  [GPL v3](https://github.com/pwollstadt/IDTxl/blob/v1.6.0/LICENSE).
  Cite Wollstadt et al., *Journal of Open Source Software* 4, 1081 (2019),
  [doi:10.21105/joss.01081](https://doi.org/10.21105/joss.01081).
- [JIDT 1.6.1](https://github.com/jlizier/jidt/tree/v1.6.1) supplies CMI
  and multivariate kernel TE. It is distributed under GPL v3 or later.
  Cite Lizier, *Frontiers in Robotics and AI* 1, 11 (2014),
  [doi:10.3389/frobt.2014.00011](https://doi.org/10.3389/frobt.2014.00011).
- See the preferred article citation in [CITATION.cff](CITATION.cff).

The original OutTE code and examples are copyright Julian Lee and are
licensed under GPL-3.0-or-later. See [LICENSE](LICENSE), [NOTICE](NOTICE)
and the [release checklist](docs/RELEASE.md). IDTxl and JIDT remain external
dependencies, with their own licensing and citation terms.
